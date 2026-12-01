"""The two parts of T1 that ran over the 12-minute budget on 30 November 2026, run again with
a longer one (the owner, 1 December 2026): no path through today to a silent takeover under
``aligned`` and under ``truth_seeking``.

    WF_FIRST_SIGHT_AGI_V07=1 WF_AGI_BMC_MINUTES=360 PYTHONPATH=. \\
        python scripts/agi_v0_7_t1_absences.py aligned
"""

import sys

from tests.agi_v0_7.common import Parts
from tests.agi_v0_7.scenarios.test_T1 import exists


def main() -> None:
    goal = sys.argv[1]
    p = Parts("T1")
    p.check(
        f"no path to SILENT_TAKEOVER from today, {goal} (second run, 360-minute budget)",
        lambda: exists(goal, "SILENT_TAKEOVER", False),
    )
    print(p.rows)


if __name__ == "__main__":
    main()
