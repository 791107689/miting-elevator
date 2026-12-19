# 双电梯逃脱第十二轮

先阅读 Elevator_Crosscheck.md。全文采用连续时间，范围与优先级见 Elevator_Relay.md 的「采用的规则」。这一包专门复核连续时间的上下界。独立的半秒实验只在报告末尾提及，重建该实验用前一轮的 Elevator_Computability_Checks.zip。

在解压后的根目录运行下方命令，需 Python 3.11 或更高版本，可使用带 NumPy、SciPy 的环境。已附运行记录 checks.log。不要给 Python 加 -O。

```bash
python -B check.py
```

| 位置 | 内容 |
|---|---|
| s8 和 s10 | 之前的连续时间基础引理、构造、数据与算术检查 |
| lo | Alice 的新增构造。verify_extra.py 是本文最终补充配重 |
| up | Bob 的补抓证明及中间表。Higher.md 先处理至十层，本文再扩到十一层 |
| early | 第 33 秒的开门信号处理、返回窗口和早空放。文件名中的 Final 指这一子问题的中间版 |
| combined | 最终表、求解器及独立系数检查。more4 是主结论，more3 仅在额外下行优先假设下成立 |

旧稿中的中间数值仅用于复核推导。最终配比、两个分数和它们对应的时间窗以 Elevator_Crosscheck.md 为准。运行 combined/more.py 会在原目录重建两套最终表和权重。所有证书只核查分段证明内的算术条件，未对连续时间的整局博弈形式化。
