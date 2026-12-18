# Manual review capacity: model replay

From the repository root:

```sh
python lab/queue_frontier.py
python -m unittest discover -s lab -p test_queue_frontier.py
```

The command first checks the same **210** daily rows published in [the frozen queue](public/queue.csv), then varies synthetic staffing without rebuilding the evidence. It uses the 20% PD policy's modeled **50.53% review share**, 10,000 assumed applications/day, 8-hour shifts at 80% productive time, 10 minutes per normal review, an empty opening queue, and the existing shock and service timing assumptions.

| Modeled condition | Minimum staffing to have no end-of-day backlog on any day |
|---|---:|
| Base assumptions | 132 |
| Arrival surge | 172 |
| Staff shortage | 165 |
| Reviews slow down | 198 |
| Missing-PD cases | 139 |
| Combined stress | 338 |
| One-day closure | Not achievable with staffing alone |

At **132** staff the combined stress still ends day 30 with **41,780** cases waiting, after peaking at **42,020**. At **337**, the queue recovers by day 30 but is not empty at every day end (it peaks at 40). That distinction is why the threshold for this specific condition is 338. During the closure, 5,053 modeled cases arrive while capacity is zero, regardless of staffing.

In the Operations page, the minimum uses the selected stress, rollout percentage, time horizon and opening queue. The figures above hold those other controls at the documented defaults.

The Operations CSV filename identifies the simulated policy, stress, rollout, horizon and queue settings. This distinguishes downloads from separate runs without changing ledger columns or the separately published frozen queue CSV. Use the page's **Copy link** to share the exact controls alongside that download.

These are sensitivity checks under simulated inflow, capacity and service time. They neither forecast a bank queue nor provide a staffing budget or authorize a cutoff or rollout. See the [study protocol and decision boundary](GUIDE.md).
