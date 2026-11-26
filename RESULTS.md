# Results and Discussion

Fill in every **[FILL IN]** using the CSV files in `results/` (or the tables printed by `run_experiments.py`).
The explanations below follow from how `simulator.py` works. Confirm each one against your actual numbers before presenting.

Graphs:
- `results/exp1_stations_hidden.png`, `exp2_size_hidden.png`, `exp3_stations_nohidden.png`, `exp4_size_nohidden.png` (from `make_plots.py`)
- `results/comparison_throughput_rts_on.png` and `results/comparison_delay_rts_on.png` (from `make_comparison_plots.py`)
- `results/collision_rate.png` (from `make_comparison_plots.py`)

## Reference: how long each part takes (default settings)

Values are in 9 µs slots, rounded up as in `build_timing()`.

| Payload | DATA frame | Without RTS/CTS (DATA + SIFS + ACK) | With RTS/CTS (RTS + SIFS + CTS, then SIFS + DATA + SIFS + ACK) | Extra cost of RTS/CTS |
|---|---|---|---|---|
| 100 bytes | 5 slots | 10 slots | 8 + 12 = 20 slots | +10 slots (doubles) |
| 1500 bytes | 28 slots | 33 slots | 8 + 35 = 43 slots | +10 slots (about 30%) |
| 2300 bytes | 41 slots | 46 slots | 8 + 48 = 56 slots | +10 slots (about 22%) |

Two facts explain almost every result:
1. **RTS/CTS adds a fixed cost of about 10 slots per packet**, no matter how large the packet is.
2. **A collision without RTS/CTS wastes the whole frame time** (10 to 46 slots), while a collision with RTS/CTS wastes only the 8-slot handshake.

## Experiment 1: Number of stations, hidden terminals present (1500-byte packets)

**Teacher's question:** explain the change from 5 to 20 stations.

**Results:** [FILL IN: throughput, collision rate, and delay at 5 and at 20 stations, RTS/CTS off and on]

**Explanation:**
- With hidden terminals, the two groups cannot hear each other, so a station from one group has no idea when the other group is transmitting.
- Without RTS/CTS, a 1500-byte frame leaves about 33 slots in which a hidden station can start sending and destroy it.
- Going from 5 to 20 stations puts many more backoff counters in the other group. The chance that at least one of them reaches zero during those 33 slots goes up sharply, so collisions increase.
- Each collision doubles the contention window and wastes a full frame, so delay rises and more packets reach the retry limit and are dropped.
- With RTS/CTS, only the 8-slot handshake is exposed. After the CTS, every station stays quiet. So the damage from more stations is much smaller.
- [FILL IN: say whether RTS/CTS overtook RTS/CTS off at 20 stations, and at which station count the crossover happens. The "Which is better for throughput?" output of `run_experiments.py` shows this.]

## Experiment 2: Packet size, hidden terminals present (10 stations)

**Teacher's question:** explain 100 bytes to 1500 bytes.

**Results:** [FILL IN: throughput, collision rate, and delay at 100 and 1500 bytes, RTS/CTS off and on]

**Explanation:**
- At 100 bytes the DATA frame is only about 5 slots, so a collision without RTS/CTS wastes little airtime. The fixed 10-slot cost of RTS/CTS doubles the time per packet, so RTS/CTS is expected to lose here.
- As the packet grows toward 1500 bytes, each unprotected collision wastes more and more airtime (up to about 33 slots), and the window in which a hidden station can interfere grows too.
- The RTS/CTS cost stays at about 10 slots, so it becomes a smaller share of each packet (about 30% at 1500 bytes).
- So the expected pattern is: RTS/CTS off wins for small packets, RTS/CTS on wins for large packets, with a crossover somewhere in between.
- [FILL IN: the packet size where the lines cross in your results.]

## Experiment 3: Number of stations, no hidden terminals (1500-byte packets)

**Teacher's question:** explain why there is no change in the lines.

**Results:** [FILL IN: throughput, collision rate, and delay from 2 to 30 stations, RTS/CTS off and on]

**Explanation (confirm against your graph):**
- Without hidden terminals, every station hears every other station. A station freezes its backoff counter whenever anyone is transmitting.
- So collisions happen only when two counters reach zero in the same slot. This is much less often than in the hidden terminal case, but with many saturated stations and a small starting contention window (15) it still happens often enough to matter.
- Traffic is saturated (every station always has a packet), so the channel is almost always busy. Total throughput is then set by how long each successful exchange takes, not by how many stations are waiting. That is why the lines stay close to flat as stations are added.
- At 1500 bytes, the cost of RTS/CTS (a fixed 10 slots per packet) and its benefit (collisions that cost 8 slots instead of 33) come out almost equal. This is the break-even region seen in Exp 4. So the RTS/CTS off and on lines stay close together and barely change as stations are added, because neither mode has a clear advantage at this packet size. [FILL IN: confirm this against your graph]
- [FILL IN: any small trend you do see (for example collision rate creeping up at 30 stations), and say it is small.]

## Experiment 4: Packet size, no hidden terminals (10 stations)

**Teacher's question:** explain 1500 to 2500 bytes. This is the region of the graph where the RTS/CTS off and on lines cross, so it is the key point of the project: the packet size at which RTS/CTS becomes worth using.

**Note:** the packet sizes tested are 1500 and 2300 bytes (the largest in `run_experiments.py` is 2300, close to the 802.11 maximum frame size of 2304 bytes), so the "2500" is just where the graph ends. To locate the crossover more precisely, add `1750` and `2000` to `PACKET_SIZES` in `run_experiments.py` and rerun.

**Results:** [FILL IN: throughput, collision rate, and delay at 1500 and at 2300 bytes (and any new sizes), RTS/CTS off and on]

**Explanation (confirm against your graph):**
- Even without hidden terminals, 10 saturated stations that start with a contention window of 15 collide fairly often (several attempts out of every ten).
- Without RTS/CTS, every collision wastes the whole frame time (33 slots at 1500 bytes, 46 slots at 2300 bytes). With RTS/CTS, a collision wastes only the 8-slot handshake.
- RTS/CTS costs a fixed 10 extra slots per packet. That is about 30% at 1500 bytes but only about 22% at 2300 bytes, so its relative cost shrinks as packets grow, while the cost of each unprotected collision keeps growing.
- So there is a break-even size: below it, RTS/CTS off is ahead (its overhead is not worth paying), and above it, RTS/CTS on is ahead (the cheaper collisions outweigh the overhead).
- Rough sanity check (standard saturation reasoning for 10 stations, not a result from your simulator): the two modes come out nearly equal around 1500 bytes, with RTS/CTS on ahead by 2300 bytes. That fits the crossover the teacher pointed at. Use your CSV for the real numbers.
- [FILL IN: the packet size where the lines cross, and the throughput of each mode just before and just after the crossing.]

## Comparison of Experiments 1, 2, 3 (and 4) with RTS/CTS on

See `comparison_throughput_rts_on.png` and `comparison_delay_rts_on.png`.

- Left graphs: Exp 1 (hidden) vs Exp 3 (no hidden) as the number of stations changes.
- Right graphs: Exp 2 (hidden) vs Exp 4 (no hidden) as packet size changes.
- With RTS/CTS on, the hidden-terminal lines should sit close to the no-hidden lines, because the handshake protects the DATA frame. [FILL IN: how close they actually are.]
- Any remaining gap comes from collisions during the RTS/CTS handshake itself, which hidden terminals still cannot hear.

## Collision Rate (separate discussion)

See `collision_rate.png`. Collision rate is the number of failed attempts divided by the total number of attempts.

- **Hidden terminals, RTS/CTS off:** highest collision rate, rising with the number of stations and with packet size, because the whole frame is exposed. [FILL IN: values]
- **Hidden terminals, RTS/CTS on:** much lower, because only the 8-slot handshake can collide. [FILL IN: values]
- **No hidden terminals (both modes):** lower than with hidden terminals, because collisions happen only when two backoff counters hit zero in the same slot, but not zero. Collision rate is also similar for any packet size here, since it depends on backoff and not on frame length. What changes with packet size is how much each collision costs. [FILL IN: values]
- **Important:** a lower collision rate does not automatically mean higher throughput. RTS/CTS lowers the collision rate, but it also adds overhead to every packet, which is why throughput and collision rate have to be read separately.
- **Detail on counting:** the collision rate counts failed attempts. With RTS/CTS on, an attempt that fails is an RTS collision, which is cheap. Without RTS/CTS, an attempt that fails is a lost data frame, which is expensive. Two modes can have similar collision rates and very different wasted airtime.

## Summary

[FILL IN the numbers, then keep or edit the wording]

1. **When hidden terminals are present**, collisions grow with more stations and larger packets. RTS/CTS limits the damage by exposing only the short handshake instead of the full frame. It helps most with many stations and large packets.
2. **When hidden terminals are absent**, collisions are less frequent, so RTS/CTS mostly adds overhead for small and medium packets. The break-even point moves to larger packets (about [FILL IN] bytes in Exp 4), beyond which RTS/CTS on gives higher throughput.
3. **For small packets**, the fixed RTS/CTS overhead is too large compared with the data being sent, so RTS/CTS is not worth it even with hidden terminals. The crossover is at about [FILL IN] bytes with hidden terminals (Exp 2) and about [FILL IN] bytes without them (Exp 4).
4. **Collision rate and throughput must be judged separately**: RTS/CTS lowers collisions but also adds overhead per packet.
5. **Answer to the project question:** RTS/CTS is beneficial when hidden terminals exist and packets are large or stations are many. It is not worth it for small packets. Without hidden terminals it only pays off at larger packet sizes, so hidden terminals are expected to move the break-even point to smaller packets. [FILL IN: confirm with the Exp 2 and Exp 4 crossovers]

## Limitations

- Simplified MAC-level model: no DIFS, no propagation delay, no capture effect, no bit errors, and only two groups of stations for hidden terminals.
- Each setting is averaged over only a few short runs, so small differences between lines may be noise.
