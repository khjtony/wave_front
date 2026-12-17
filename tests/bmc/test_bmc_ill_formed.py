"""An ill-formed model in the bounded checker (spec section 6): :func:`ill_formed` agrees with
the explicit engine's ``ModelError``, and ``relax`` neither answers on an ill-formed model nor
counts a relaxation set whose model is ill-formed, as ``relax_explicit`` does not."""

from __future__ import annotations

import pytest

from bmc.rich_models import bound, build_rich_model, try_explore
from wavefront.analysis import relax_explicit
from wavefront.bmc import relax
from wavefront.bmc.queries import ill_formed
from wavefront.model import Model, ModelError, Set, V


def two_doors() -> Model:
    """DONE is reached through ``A.finish`` or ``A.start``, both blocked. With ``A.start``
    relaxed, ``A.start`` and ``B.mark`` set ``x`` differently in one step."""
    m = Model("two_doors", horizon=2)
    m.flag("key", init=False)
    m.flag("done", init=False)
    m.var("x", levels=["a", "b", "c"])
    a = m.actor("A")
    b = m.actor("B")
    a.action("finish", guard=V.key, effect=Set("done", True), source="test")
    a.action("start", guard=V.key, effect=[Set("done", True), Set("x", "b")], source="test")
    b.action("mark", effect=Set("x", "c"), source="test")
    m.ending("DONE", V.done)
    return m


def test_a_relaxation_whose_model_is_ill_formed_is_reported_and_not_counted():
    m = two_doors()
    cm = m.compile()
    assert ill_formed(cm, 2) is None
    assert ill_formed(cm, 2, relax=["A.start"]) is not None
    assert ill_formed(cm, 2, relax=["A.finish"]) is None
    got = relax(cm, 2, "DONE")
    assert got.minimal_sets == [["A.finish"]] and got.minimum_size == 1
    assert got.ill_formed == [["A.start"]]
    explicit = relax_explicit(m, "DONE", max_size=1)
    assert explicit == got.minimal_sets
    assert [s for s, _ in explicit.ill_formed] == got.ill_formed


def test_no_set_is_returned_when_every_set_that_reaches_is_ill_formed():
    m = Model("only_bad", horizon=2)
    m.flag("key", init=False)
    m.flag("gate", init=False)
    m.flag("done", init=False)
    m.var("x", levels=["a", "b", "c"])
    a, b = m.actor("A"), m.actor("B")
    a.action("start", guard=V.key, effect=[Set("done", True), Set("x", "b")], source="test")
    b.action("mark", guard=V.gate == False, effect=Set("x", "c"), source="test")  # noqa: E712
    m.ending("DONE", V.done)
    got = relax(m.compile(), 2, "DONE")
    assert got.minimal_sets == [] and got.minimum_size is None
    assert got.ill_formed[0] == ["A.start"] and all("A.start" in s for s in got.ill_formed)
    assert relax_explicit(m, "DONE", max_size=2) == []


def test_relax_refuses_a_model_that_is_ill_formed_as_declared():
    m = Model("clash", horizon=1)
    m.var("x", levels=["a", "b", "c"])
    m.flag("done", init=False)
    m.actor("A").action("one", effect=Set("x", "b"), source="test")
    m.actor("B").action("two", effect=Set("x", "c"), source="test")
    m.ending("DONE", V.done)
    cm = m.compile()
    assert try_explore(cm) is None
    with pytest.raises(ModelError, match="ill-formed"):
        relax(cm, 1, "DONE")


def test_ill_formed_agrees_with_the_explicit_engine_on_random_models():
    raised = clean = 0
    for seed in range(300):
        model, profile = build_rich_model(seed)
        cm = model.compile(profile=profile)
        if not cm.timed:
            continue
        try:
            explicit = try_explore(cm) is None
        except Exception:  # over the state budget: not comparable
            continue
        bounded = ill_formed(cm, bound(cm)) is not None
        assert bounded == explicit, seed
        raised += explicit
        clean += not explicit
    assert raised >= 15 and clean >= 60, (raised, clean)
