# 如何复核归档

本次整理按 Linux x86-64、Python 3.12、NumPy 2.3.5、SciPy 1.17.0、GNU g++ 14.2 测试。需要 Bash 与 GNU coreutils。C++ 部分使用 C++17、OpenMP 和运行时编译的共享库，应把工作树放在可写且允许加载本地共享库的文件系统。完整检查需要数 GB 可用内存。

## 三种运行方式

先在项目根目录安装 Python 依赖。保留断言，不要启用 Python 的 `-O`。

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
bash verify.sh
```

| 命令 | 实际检查的内容 |
|---|---|
| `bash verify.sh` | 校验两个快照的文件摘要，运行连续时间的算术证书和可计算性研究的有限算例 |
| `bash verify.sh witness` | 再编译 C++ 回放第 885 行的延伸策略，检查十二张固定签与相同观察下的行动一致性 |
| `bash verify.sh full` | 再从有限程序库重建第 25 秒的受限策略树，用整数检查双方最优回应 |

完整复核的成功标志如下。分子、分母同时除以三万亿即为 1/2。脚本显式检查了整数证书的存在和这行输出，避免缺少权重时只运行到质量恒等式。

```text
independent exact best responses: OK 3000000000000 3000000000000 6000000000000
Restricted game value verified: 1/2.
```

## 只读一条结果

- 连续时间的两端见 [第十二轮结论](../continuous/Elevator_Crosscheck.md)。复算只需执行 `python -B continuous/check.py`。其中 [more4](../continuous/combined/more4_coverage.csv) 是默认计分表，[more4 的权重](../continuous/combined/more4_upper.json)中 manual 为整数方案，support 是有理数方案。more3 需额外的下行优先约定。
- 受限版的一半见 [第十轮报告](../discrete/Elevator_Triples.md)和[后续复核](../computability/Elevator_Computability.md)。程序内部一个时间单位等于半秒，因此参数 `50 50` 两方均对应第 25 秒。程序行号从 0 开始，签号从 1 开始。
- 想看反例的每次操作，可读 [witness.log](../computability/game/witness.log)，或进入 `computability/game/` 运行 `python -B witness.py --verbose`。如需进一步核对签号与原策略树的对应关系，在该目录运行 `python -B rebuild.py`。这些额外命令的详细说明见 [computability/README.md](../computability/README.md)。

## 文件约定与局限

三个目录各自保留当轮原始文件。此前的 Crosscheck、Computability、Triples 复核压缩包分别对应 `continuous/`、`computability/`、`discrete/`。同名文件请在各自目录使用。历史报告里提到的更早独立压缩包没有逐一附上。最终连续界所需的前置脚本已在 `continuous/` 下保留。

重新做搜索可能改写中间表。先在干净副本运行核验，需要重算时请另开工作树。所有证明文稿均是研究记录，完整复核通过也不等于程序已形式化证明整个连续博弈，亦不代表已判定迷亭常数的可计算性。
