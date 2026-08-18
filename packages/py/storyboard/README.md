# kt-storyboard

Splits Content IR into timed shots at a max cadence (default ≤ 3 s) for short-form
retention. Enforces duration budget ± 5%.

```python
from kt_storyboard import plan_shots

shots = plan_shots(ir, cadence=2.6)
```