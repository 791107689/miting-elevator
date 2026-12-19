# 双梯逃脱，第十轮复核包

先读根目录的 Elevator_Triples.md。目录中的两类实验各自使用自己的时钟。所有编号从 0 开始。

## 连续时间

连续模型的推导分几层。Elevator_Relay.md 说明规则、早穿六路、交替扣车、绝大部分追捕分类及整局归约。s8/main/Lower.md、s8/short/Short.md、s8/upper/Upper.md 分别改进二楼、九楼和追捕。最后以 continuous/lower/Lower.md 和 continuous/upper/Upper.md 的改动覆盖此前同名步骤。此处的计分单位是权重，除以总重才是概率。请勿将历次权重相加。

在根目录运行下面的脚本可核对各表。新增两份 verify.py 只需标准库，旧表及搜索还需要 NumPy 与 SciPy。搜索只为生成候选，证明采用给定权重。

```sh
python -B s8/main/verify.py
python -B s8/short/verify.py
python -B s8/upper/verify.py
python -B continuous/lower/verify.py
python -B continuous/upper/verify.py
```

## 半秒模型

推荐 64 位 Linux、Python 3.12、NumPy、SciPy、支持 OpenMP 的 GNU g++。运行时请保留 Python 与 C++ 断言。完整建树需要数 GB 内存。为了让长时间回放也能复查，包里保留了压缩输入、证书、源代码和文本日志。程序会在本目录生成共享库和临时文件，建议解压至可写目录。

```sh
export OPENBLAS_NUM_THREADS=1
ulimit -s 65536
cd game
python -B verify.py full 50 50
python -B verify.py new 50 50
python -B direct.py
python -B adaptive.py
python -B clock.py
python -B four.py
python -B reveal.py
```

- full 是 3464×4551 的原始行列。new 追加 24 种续局，每种带两种开局。两次 verify.py 均从脚本重建信息树，核对终端配对总质量恒等式和双方实现计划，最后用 Python 整数自底向上求最佳应对。50 是半秒单位的 25 秒。full 和 new 的对应日志为 verified.log 和 newcheck.log。
- data/merged.npz、resolve.npz、proof8.npz、rowbase.npy、roweight.npy 组成上一轮修正后的输入。expand.py 和 oracle.py 加载时使用后两个文件覆盖手工 11 号，其余手工策略一并参与。full 和 new 共享原始对局的结算输入。direct.py 对新增 28 条的两种前缀逐一重放，取消双梯提前判胜。它还比较其中 24 条与整局求解实际用到的结果。
- triples/README.md 说明如何独立重建八楼全部旧三元和另一套手写方案。game/data/bad0_50.npz 来自 triples/bad0_50.npz。adaptive.py、clock.py 只需对 185 个相关对手重算。没有旧冲突的组合因旧动作始终可选，也就不必重算。clock.py 用 28 条，包含 24 条和 4 条后续发现的路线。每种只加未补按上行的版本。
- four.py 用集合运算求出四人中可同时赢的极大集合。按二进制位顺序对应 23、54、71、87。reveal.py 只用 cracked.npz 中的两个脚本，先证明可以兼顾全部，再去掉双梯提前判胜，验证胜负和时刻。日志中 15 表示四人全赢。时间行依次是秒、Alice 所在大厅、两梯楼显、两扇门和五项指令。隐藏值为 −1。门 2、3、4 对应开启中、全开和关闭中。最后四行以半秒为单位。
- 从头搜索可在 game 中依次运行 fresh.py、hunt.py、late.py、crack.py、more.py，搜索会重写小型策略文件。前 3 个程序分轮对未解决的三元做贪心覆盖。crack.py 测试固定脚本，more.py 用兼容前缀合并，然后逐批删掉不需要的路线。各轮模板可能有重复，计数按实际测试的参数行给出。
- 需要重新训练时，在 game 中运行下列命令。pre_full.npz 与 pre_new.npz 只提供初始候选集。fast.py 的结果写到 fast_ 开头的文件，不会改动 proof_ 开头的证书。HiGHS 的基选择可能因环境变化而改变。adjust.py 专门针对附带的 fast_new_50_50.npz，把万亿分之一的缺口用整数优化补齐。只核验证书无需重训或运行 adjust.py。旧库的两个端点取自不同迭代的最佳策略。

```sh
g++ -O3 -std=c++17 -fPIC -shared cover.cpp -o parallel.so
python -B fast.py full 50 50 700
python -B fast.py new 50 50 700
```

复核边界包括半秒程序的输入矩阵、模拟器、局部动作库和信息集定义。独立最佳应对共用同一个物理引擎。连续模型的算术脚本不会替代对连续时间分支是否完备的人工审阅。

## 五五开与十二张签的附加检验

在 game 目录沿用上述环境。

```sh
python -B critical.py
python -B opening.py
python -B twelve.py
python -B extend.py
```

critical.py 不依靠三元位集合扫描，直接对每个剩余三人组以等权反推能赢几局。opening.py 核对 24 条版本的 Bob 在所有正权终局中都选择同一首站。twelve.py 用整数将其拆成 12 条确定性的观察策略，检查 Alice 最强应对和每一张签的得分。tickets.npz 的 bits 表把 Bob 行动序列按位分派到十二张签。最低位对应第一张签，根为 4095。单张签仍要根据本人的观察走不同分支。

extend.py 重新建立增加 30 种续局的整树，将第 24 种为止的证书中 Bob 的策略补到新观察路径上。最后对全部 Alice 行动求最佳回应。wide.npz 保存扩展后 Bob 的整数权重。30 条库的下界可直接沿用 24 条库的 Alice 策略，因为 Bob 的行动规则与备选程序保持原样。28 条库夹在两者之间。运行时需要和完整核验相近的内存。

## 固定十二张签，单独延长 Alice 的选择时间

在 game 目录执行。support.npz 和 tickets.npz 已提供，可以直接运行后面的程序。若要重算输入，先运行 twelve.py，然后运行含 --rebuild 的命令。

```sh
python -B seventh.py --rebuild
python -B know.py
python -B eight.py
python -B observed.py
```

seventh.py 重算 Bob 的终端标签，将在这副签上权重始终为 0 的列去掉。剩余 137 列代表在不同历史中可能出现的后续，包含重复效果，不能视为独立等概率 Bob。用 Alice 新截止时刻的终端标签和原 Bob 标签配对，检查总质量上下极值都是 12。know.py 在截止时刻允许 Alice 预知对手，求出放宽后的上限。eight.py 直接提取 Alice 确定性最佳回应，按十二张签逐张核对，best_56.npz 中的 idx 是其选中的行动序列号。observed.py 给出相应代表轨迹，列格式同 reveal.log。
