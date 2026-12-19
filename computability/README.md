# 迷亭常数第十一轮复核包

先读 Elevator_Computability.md。旧的调度细节见 Elevator_Relay.md 开头。方案对应本文的数学模型，不用于控制真实电梯。

## 证明和依赖

- method/Certificates.md 给出签数有界的有理性、分数枚举、抛币截断和半秒树的充要条件。
- time/Continuous.md 给出连续时间的单方有限程序归约、连续参数优化，以及固定网格的局限。第 5 节局部算例引用旧 s8/upper/Upper.md，其他章节不依赖该节。
- pos/Positive.md 证明按最后一次行动时刻截断的反例。
- neg/Negative.md 给出 512 签正保底、停机与有限输出反例、无最优应对例子和固定两方的半秒收益分类。neg/Proposal.md 把一族困难数嵌入固定 Alice 的保底，其第 1 节给出十三楼版的防守入口。
- method/Single.md 与 pos/TreePolicy.md 是良基树编码的两份推导。前者用公开编号，后者交织所有树。两份同依赖 neg/Negative.md 的保底打法，前者还使用 neg/Proposal.md 的顶楼引理。两文各节采用各自的符号。半秒正保底判定的承诺与上限见 pos/TreePolicy.md 末节。
- 证明中的不确定处和结论范围见主报告。连续模型没有执行状态全穷举。算式脚本只核对各文所列的数值关系。

## 用标准库检查算式与候选分数

在解压后的根目录执行，不要启用 Python 的 -O 选项。

```bash
python -B pos/verify.py
python -B pos/tree_check.py
python -B neg/check.py
python -B method/single_check.py
python -B method/spectra.py 6
```

## 游戏程序

在 Linux、Python 3、NumPy、SciPy、支持 C++17 和 OpenMP 的 g++ 下测试。上一轮数据和证书均已内附。快速回放使用存好的 25 秒策略树投影，核对 12 张签无重无漏、每条路径真正到一楼、相同观察史下动作一致。完整复核再从原始策略表重建投影，另做独立整数质量恒等式和最优回应检查。完整计算会用较大内存。

```bash
cd game
export OPENBLAS_NUM_THREADS=1
ulimit -s 65536
python -B -u witness.py --verbose
python -B -u rebuild.py
python -B -u verify.py new 50 50
```

程序编号从 0 起，签号从 1 起，C++ 内部时间是半秒整数。日志中 choice 五项依次为轿厢编号、目标层位掩码、是否登车、外呼方向、是否打断。位掩码中第 f 位表示 f 楼，A 为 0，B 为 1，未选车为 -1。为缩短日志，纯等待等帧未全部打印，程序仍每半秒走一次物理结算。模拟器不是定时自动机判定器，两者在报告中分开讨论。

## 可选的续招发现过程

仍在 game 内执行。三个脚本共用本地 work 子目录。前两步生成备选前缀及续招的轨迹，最后按观察史尝试拼合。搜索允许初步胜利标记，最终 12 张签结论由独立的 witness.py 以安全到达为准。穷举范围限于给定续招族。直接验证见上节，无需运行搜索。

```bash
mkdir -p work
python -B prefix.py
python -B spray.py
python -B reactive.py
```
