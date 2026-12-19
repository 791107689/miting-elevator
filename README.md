# 迷亭常数 · 双电梯追逃问题

十三层楼，两部电梯。Alice 在十二楼，Bob 从一楼来抓她。楼显能告诉她一部车到了哪一层，却不会告诉她 Bob 在不在里面。**如果对方知道她的打法，只看不到她私下抽到的那一签，Alice 还能保住多大的胜率？**

[原题与补充规则](docs/PROBLEM.md) · [研究经过和纠错](docs/HISTORY.md) · [最新上下界](continuous/Elevator_Crosscheck.md) · [可计算性](computability/Elevator_Computability.md) · [复核说明](docs/REPRODUCE.md)

**研究暂停于 2026-12-20。精确值和可计算性均未解决。** “迷亭常数”是这个项目给下式起的名字。

$$
V=\sup_{\sigma}\inf_{\tau}\Pr_{\sigma,\tau}(\text{Alice 获胜}).
$$

## 目前知道多少

| 问题 | 结果 | 适用范围 |
|---|---|---|
| Alice 在整局中至少能保住多少 | **大于 10.02826476%** | 连续时间，允许按合法观察调整行动 |
| Bob 能把她的保证胜率压到多少 | **小于 63.89898952%** | 同一模型，采用保守调度和可复核整数权重 |
| 双方在半秒网格上改招至第 25 秒 | **恰好 1/2** | 限定 3,512 个 Alice 程序、4,551 个 Bob 程序及相容的切换 |
| 固定上述一套 Bob 的十二张签，让 Alice 多看一会儿 | **12 张全破** | 只针对这套固定策略，不能外推到任意 Bob |

连续时间界由手工分支论证和有理数核验共同得到。程序会检查 99 行、23 列的追捕表、前后权重、时间不等式及线性规划证书。证明仍依赖研究者列出的分支覆盖全部合法情况。复核脚本没有遍历连续时间里所有可能的策略。

## 为什么多看一眼就能改变胜负

有两局在第 23 秒都显示一部车在十二楼、一部在十一楼。Alice 站在十一楼，面前的门在一局里已经全开，在另一局里还在重开。她可以据此决定是立即下楼，还是留下来放空车。靠这个差别，一套临场策略能赢下原来无法全部兼顾的四局。见[十一楼的四局](discrete/Elevator_Triples.md)。

反过来，Bob 在第 33 秒的一个候选上界也栽在这个细节上。电梯显示十二楼，既可能在该层开门，也可能只是路过。站在本层的人能区分这两种情况，计算胜率时也得允许她分别行动。[最终修补](continuous/Elevator_Crosscheck.md)单独计算了这两类路线。

## 以后接着做，从哪里开始

1. 先读[规则](docs/PROBLEM.md)，尤其是永久留守、开门与离站同刻、车内看不到外部信息这三处。
2. 从[研究经过](docs/HISTORY.md)挑一条路线。若关心数学上的可计算性，先看[时间截断的反例](computability/pos/Positive.md)。若关心策略，先看[十二签的逐步回放](computability/game/witness.log)。
3. 在 Linux 下执行 `bash verify.sh`。想连半秒模型的完整证书也重建，就用 `bash verify.sh full`。依赖和预期输出见[复核说明](docs/REPRODUCE.md)。

| 目录 | 内容 |
|---|---|
| [continuous/](continuous/) | 第十二轮连续时间上下界、依赖证明、最终配重和检查器 |
| [computability/](computability/) | 可计算性研究、受限博弈证书、十二签反例和程序 |
| [discrete/](discrete/) | 较早的半秒策略实验、三人和四人组合、切换时刻测试 |
| [history/](history/) | 旧版研究手稿。含已修正的假设和已撤回的数值，引用前请对照纠错记录 |

问题源自 [Mathematics Stack Exchange 上的原帖](https://math.stackexchange.com/questions/5133107/an-interesting-elevator-escape-problem-is-there-a-solution)。原作者提出题目，后续讨论补充规则。仓库收录了使用 AI 辅助推导、编程和核对的研究笔记。没有把原作者未明确的调度细节当作原帖规定。

有缘再见。
