# CPiRi(ICLR-2026)

> 论文链接: https://arxiv.org/pdf/2601.20318
>
> 源码仓库: https://github.com/JasonStraka/CPiRi

## 引言

### 研究背景

多元时间序列预测 (MTSF) 在金融、交通等领域至关重要，其核心挑战之一是如何有效建模通道（变量）间的相互关系。当前的研究主要分化成两种范式，它们陷入了一个两难的权衡：

![CD vs CI 范式权衡](https://internal-api-drive-stream.feishu.cn/space/api/box/stream/download/authcode/?code=NjZhMTZjNjdkMjEyYjFkOGQyMjExZjkxMmFhMjY2YTJfOWUyYzNmMjQ1MDhlMGMzMzg4ZDkyZDU1MzVjOWIwNjBfSUQ6NzYzMzY4OTYyODAzMzYzMzQ3NV8xNzc5MjQ0MTE5OjE3NzkyNDc3MTlfVjM)

- **通道依赖 (Channel-Dependent, CD) 模型**：从图神经网络到Transformer，CD模型显式地建模跨通道关系。但其致命缺陷在于，模型常常**过拟合训练数据中静态的通道位置排列**，而不是学习基于语义的关联。如图1所示，它们会"记住"通道顺序，当推理时遇到通道排列变化或新增通道（现实动态系统中常见，如传感器网络演变）时，性能会灾难性崩溃。
- **通道独立 (Channel-Independent, CI) 模型**：如DLinear、PatchTST，它们独立处理每个通道，这天然对噪声和**通道异质性**具有鲁棒性。然而，忽视跨通道交互意味着牺牲了多元分析的核心优势，限制了预测性能。

因此，一个根本性的困境摆在面前：**CD模型能捕捉关键交互但缺乏适应性，CI模型能确保鲁棒性但代价是放弃关系推理**。本文认为，理想模型应实现**通道置换不变性 (Channel Permutation Invariance, CPI)**，即在通道顺序改变或新增时仍能保持性能，同时不牺牲交互建模能力。

为验证这一需求，论文引入CPI诊断测试：真正理解了通道关系的模型，在通道随机打乱时应表现稳定。测试结果揭示SOTA CD模型的惊人脆弱性，例如在PEMS-08数据集上，Informer在通道打乱后误差增加了超过400%，这证实了其对位置记忆而非关系推理的依赖。因此，CPI诊断是暴露模型索引依赖和拓扑依赖的关键试金石，而这两种依赖正是阻碍模型在结构/分布共漂移场景下部署的失败模式。

### 本文提出的CPiRi框架

为解决上述困境，本文提出**CPiRi** (**C**hannel **P**ermutation-**I**nvariant **R**elational **I**nteraction) 框架，以CPI的方式建模跨通道依赖，融合CI和CD的优势。CPiRi整合了**两大核心创新**：

1. **基于时空解耦的模型架构**

   - **冻结的预训练时间编码器 (CI部分)**：负责独立提取每个通道的时序特征，保留CI模型的鲁棒性与抗噪性。
   - **轻量且可训练的空间模块 (CD部分)**：仅基于**内容（语义）线索**建模跨通道关系，完全消除对位置信息的偏好。
   - **独立预测生成器**：最后，每个通道的特征独立生成预测，强化鲁棒性。这种解耦将时序学习与关系推理分离，使模型既能继承CI的稳定性，又能捕获CD的交互能力。
2. **基于置换不变性正则化的训练策略**

   - **动态通道打乱 (Channel Shuffling)**：在每个训练步骤中，随机打乱输入和输出批次的通道顺序。
   - **强制内容驱动推理**：由于时序编码器独立处理通道，不受打乱影响，而空间模块每次接收到的都是随机排列的通道集合。为了持续最小化损失函数，模型无法依赖位置线索（如"第3个通道总是噪声"），必须学会仅根据时序特征向量的内在内容来识别关系。这迫使模型从记忆静态相关性，转变为学习一种可泛化的关系推理**元技能**。

### 主要贡献

1. **提出CPiRi框架**：通过通道置换不变的关系交互，解决了CI-CD的权衡困境。
2. **时空解耦架构**：结合了冻结的预训练时序编码器（CI）和基于内容的轻量空间模块（CD）。
3. **置换不变正则化策略**：通过训练时通道打乱，强制模型进行内容驱动的关系推理。
4. **卓越的实验效果**：在多个基准上取得SOTA结果，且在通道打乱下性能几乎无退化；对未见通道（如仅用一半通道训练）展现出强归纳泛化能力；在低数据场景下鲁棒性提升明显，优势最大。

## 相关工作

### 通道依赖 (Channel-Dependent, CD) 模型

CD模型是MTSF研究的主流，其核心思想是显式建模不同通道（变量/传感器）之间的相互影响。

- **早期探索与图神经网络 (GNNs)**：早期方法如MTGNN，利用图结构来学习通道间的空间依赖。然而，这类方法通常学习到的是**固定的、静态的**图关系，难以适应随时间动态变化的真实世界网络。
- **基于 Transformer 的方法**：随着Transformer的流行，Crossformer等模型将其引入MTSF，试图捕获复杂的跨通道依赖。但一个关键缺陷随之暴露：**模型极易过拟合通道的固定顺序（位置）**。典型做法是直接对通道序列应用位置编码，导致模型倾向于记忆通道的索引（例如"第3个通道"），而非学习通道数据内在的、基于内容的语义关联。
- **近期改进与仍存的根本性问题**：许多近期研究专注于通过更复杂的架构来提升鲁棒性或泛化能力，例如自适应超图、通道对齐Transformer、双解混结构、上下文感知Transformer，或是显式关注隐空间泛化的工作。这些方法**倾向于增加模型复杂度，但并未从根本上解决位置依赖**这一核心痼疾。
- **大模型时代的挑战**：最近的大型预训练模型如Timer-XL，虽然在许多任务上能力强大，但对于典型的MTSF任务而言可能"水土不服"。它们通常需要**海量数据的预训练和巨大的计算开销**，在小数据集上性能不佳，且在实际应用中存在内存限制和扩展性问题。本文提出的CPiRi框架，尽管主要设计目标是CPI，但其解耦设计恰好提供一个优势：**无需海量数据和复杂的空间预训练**，因而成为一个更实用、更有效的解决方案。

### 通道独立 (Channel-Independent, CI) 模型

CI模型构成了另一条并行的研究路径，其哲学是优先鲁棒地建模每个通道自身的时间模式。

- **经典代表与优势**：以DLinear和SOTA的PatchTST为代表，它们将每个通道视为一个独立的序列进行处理。这种方式**天然就具有高效率和高鲁棒性，并且完全具备置换不变性**（因为通道间没有交互，打乱顺序不影响任何单一通道的处理）。
- **根本局限性**：其天生弱点在于**完全忽略了跨通道的动态交互**。这相当于放弃了多元时间序列分析最核心的优势—利用变量间的互补信息来提升预测精度。
- **基础模型的新前沿**：近期出现的基础模型如Chronos-Bolt、Sundial，将大规模预训练的概念引入时间序列。部分工作甚至在多源数据集上训练，或提出预测曲线形状等新颖目标。而本文CPiRi的独特贡献在于，它**首次有效地将强大的预训练单变量基础模型（Sundial）整合到多元预测任务中**。通过将Sundial作为一个冻结的特征提取器，CPiRi将关系学习的挑战完全剥离出来，使得一个规模更小、更专门化的空间模块能够专注于学习可泛化的空间交互。

## 模型

### 问题定义

标准的多变量时间序列预测（MTSF）问题可公式化如下：对于包含$C$个通道（变量/节点）的多元时间序列，给定历史数据$\mathcal{X}=\{X_{1},...,X_{L}\}\in\mathbb{R}^{L\times C}$，其中$X_{t}\in\mathbb{R}^{C}$是$t$时刻所有通道的观测向量，$L$是回溯窗口长度。任务是预测未来$T$个时间步的值$\mathcal{Y}=\{X_{L+1},...,X_{L+T}\}\in\mathbb{R}^{T\times C}$。

### 框架总览

![CPiRi框架总览](https://internal-api-drive-stream.feishu.cn/space/api/box/stream/download/authcode/?code=NTUzOWM5NmFlYmVhMmVhNTAxYTI1NTE1N2M1ZDliNzBfZWUzMDdlOTU4MzBmNzIxMzE5NGNhZDk1Zjc1NmIxMDhfSUQ6NzYzMzY4OTYyNzkxNjQwNTkzOV8xNzc5MjQ0MTE5OjE3NzkyNDc3MTlfVjM)

CPiRi框架将多元时间序列分**三个截然不同且顺序进行**的阶段处理，策略性地将时间学习和空间学习分离。这种解耦设计使我们能够利用强大的预训练时间先验，同时将模型训练完全集中在学习可泛化的关系推理能力上。

### 时空解耦模型

上述三阶段架构体现了CPiRi"解耦"的哲学，即战略性地利用预训练模型处理时间特征，用一个轻量级模块处理空间关系。

**阶段1：通用时间特征提取**

对于给定的输入$\mathcal{X}\in\mathbb{R}^{L\times C}$，其$C$个通道中的每一个都被**独立地**送入一个**冻结的**预训练基础模型 Sundial 的编码器。从编码器输出中提取每个通道的最终时序块表示（Patch Representation），得到一组时序特征向量$\{\mathbf{h}_{1},\ldots,\mathbf{h}_{C}\}$，其中每个$\mathbf{h}_{i}\in\mathbb{R}^{D}$是一个$D$维向量。

**阶段2：置换等变的空间交互**

这是CPiRi中**唯一可训练的核心组件**。将上一阶段得到的时序特征向量集合$\{\mathbf{h}_{1},\ldots,\mathbf{h}_{C}\}$视为一个**无序集合**，输入到一个轻量级的空间模块中。该模块由一个标准的Transformer编码器块构成。其内部的**多头自注意力机制天然具有置换等变性**，使得架构在结构上对输入顺序具有鲁棒性。此模块的唯一目标是学习一个可泛化的函数，该函数能**仅基于特征向量的内容（语义）** 来建模通道间的动态关系。其输出是一组富含空间上下文的表示$\{\mathbf{h}^{\prime}_{1},\ldots,\mathbf{h}^{\prime}_{C}\}$。

**阶段3：独立的预测生成**

在最后阶段，每个经过空间交互增强的表示$\mathbf{h}^{\prime}_{i}$被**独立地**送入冻结的 Sundial 解码器，生成最终的预测结果。这个最终的独立步骤通过在生成阶段防止结构纠缠，进一步强化了模型的鲁棒性，完成了整个解耦设计。

**解耦设计的优势**：这种解耦和冻结的设计克服了两个基本限制。第一，它迁移了从大规模外部数据学到的鲁棒时间先验，有效缓解了动态MTSF任务中的数据稀缺问题。第二，它建立了一个模块化范式，使空间模块能专注于学习跨通道动态，避免了重训练庞大整体架构的高昂计算成本，同时解决了捕捉稀疏关系模式效率低下的问题。

### 置换不变性正则化策略

解锁CPiRi泛化能力的关键在于其**训练策略**，我们将其视为一种**元学习**形式。通过让模型接触不同通道排列的分布，我们迫使它学习一种与通道的任意索引无关的、可迁移的"关系推理元技能"。

具体流程为：在训练的每一步，对输入数据$X$和目标数据$Y$的通道维度**同时施加一个随机排列**$\pi$。

- **冻结的时序编码器不受影响**，因为它独立处理每个通道。
- **空间模块**则每次都接收到一个随机排序的通道表示集合。为了持续最小化损失，该模块无法依赖任何位置线索（例如，"第三个通道总是噪声很大"这个规律完全失效了）。它唯一的选择是，学会一个基于**时序特征向量本身的内在语义内容**来识别关系的函数。

这迫使模型从记忆静态的相关性，转变为学习一种可泛化的关系推理能力。虽然此策略与元学习在提升泛化性的高层目标上有相似之处，但它主要通过专注于不变性的数据增强来运作，而非任务适应。

### 理论基础

通道打乱的实证成功根植于**置换不变性**的数学原理。本节为CPiRi如何保证学到可泛化的、基于内容的关系提供了理论论证。

**置换等变原理**：设$\mathcal{H}=\{\mathbf{h}_{1},\ldots,\mathbf{h}_{C}\}$是来自阶段1的时序特征集合。空间模块是一个函数$f:(\mathbb{R}^{D})^{C}\rightarrow(\mathbb{R}^{D})^{C}$，将$\mathcal{H}$映射到上下文感知的表示$\mathcal{H}^{\prime}$。一个函数$f$是**置换等变**的，当且仅当对于任何排列$\pi$，都满足

$f\big(\mathbf{h}_{\pi(1)},\ldots,\mathbf{h}_{\pi(C)}\big)=(f(\mathcal{H})_{\pi(1)},\ldots,f(\mathcal{H})_{\pi(C)})$。本质是，排列输入只会使输出产生相同的排列。标准的CD模型可能因过拟合位置捷径而学到非等变函数，在通道打乱时灾难性失败。由于CPiRi的编/解码器独立作用于通道（是置换不变的），而空间模块是置换等变的，因此整个CPiRi流水线由闭包性质保证是等变的。

**通过置换不变正则化强制实现CPI**：我们的训练目标是最小化在所有可能排列的分布$\Pi_{C}$上的期望损失：

$$\min_{\theta}\mathbb{E}_{(\mathcal{X},\mathcal{Y})\sim\mathcal{D},\;\pi\sim\Pi_{C}}\left[\mathcal{L}(f_{\theta}(\mathcal{X}_{\pi}),\mathcal{Y}_{\pi})\right]$$

其中$\theta$代表空间模块$f$的可训练参数。$f_{\theta}$内部任何依赖于特定顺序的非等变成分，对于大多数排列$\pi$都会产生高损失，无法最小化期望损失。因此，唯一稳定的解只能是那些本质上就具有等变性的函数。优化的过程自然会驱动学习到的函数$f_{\theta}$成为置换等变的。

**从不变量到关系学习**：开创性工作Deep Sets已经证明，集合上的任何置换等变函数都必须能分解为以下形式：

$f(\mathbf{h}_{i})=\rho(\mathbf{h}_{i},\bigoplus_{j=1}^{C}\phi(\mathbf{h}_{j}))$，

其中$\phi$是逐元素变换，$\bigoplus$是一个对称聚合函数（如求和、取平均），$\rho$是组合函数。自注意力机制正是此结构的典范实现，因为它为一个元素$\mathbf{h}_{i}$计算输出时，计算的是集合中所有元素变换后的加权和，其权重由基于内容的相似度决定。

## 实验

### 实验设置

#### 数据集

![数据集统计](https://internal-api-drive-stream.feishu.cn/space/api/box/stream/download/authcode/?code=NWI5MjExMTgzNWI5NTk3MjhlYjkyMzEzZTY0MWI5ZGZfYWEwZTUzZmRjMDQzYWQxNzliNzQzYTM2ZjUxMGJjMDJfSUQ6NzYzMzY4OTYyODQ4NjUzNjM4M18xNzc5MjQ0MTE5OjE3NzkyNDc3MTlfVjM)

实验主要在 **5个广泛使用的公共基准数据集**上进行：METR-LA, PEMS-BAY, PEMS-04, PEMS-08, SD (LargeST子集) 和 Electricity。这些数据集展现出强烈的**通道异质性**，即不同传感器捕捉到的空间关系和动态模式差异巨大，是评估通道关系建模的理想测试床。为进行可扩展性分析，还额外引入了LargeST中规模更大的子集：GBA (2,352通道), GLA (3,834通道), 和 CA (8,600通道)。选择交通数据集是因为其在实践中具有强的跨通道依赖和动态变化的传感器网络。完整的数据集规模和划分协议遵循BasicTS+标准。

#### 评估指标

采用两个标准指标：**平均绝对误差 (MAE)** 和**加权绝对百分比误差 (WAPE)**。MAE提供原始数据尺度上的直接误差度量，而WAPE能对存在分布偏移和尺度差异的数据集进行归一化，从而实现跨数据集的公平比较。论文指出MSE/RMSE是尺度依赖的，会偏向高方差序列，而WAPE避免了MAPE当真实值为零时的除零不稳定问题。

#### 基线模型

对比了全面的CI和CD模型。

- **CI模型**: DLinear, PatchTST, Chronos-Bolt, Sundial。
- **CD模型**: Informer, STID, Crossformer, iTransformer, CrossGNN, TimeXer, Timer-XL。

#### 实现细节

所有模型均基于BasicTS+基准平台，使用NVIDIA A800 GPU进行5次独立训练，采用各自的最优配置。CPiRi的dropout率设为0.3，以更好地构建稀疏空间关系。所有实验的回溯窗口 $L$ 和预测窗口 $T$ 均为336。

### 对比测试

#### 预测精度

![Table 1: 预测精度对比](https://internal-api-drive-stream.feishu.cn/space/api/box/stream/download/authcode/?code=MTYyMzU0MDQ0Yzk1ZTJkZGIyNTg5MDU4NTFkM2IyNDhfZjY5NDZmNmVjYTZlMzgzYjc1Nzg3MmUzNTJiY2I0NWVfSUQ6NzYzMzY4OTYyODk4OTY4OTAyNl8xNzc5MjQ0MTE5OjE3NzkyNDc3MTlfVjM)

如表1所示，在标准训练协议下，CPiRi在**5个基准数据集中的4个**上取得了SOTA性能，并显著优于现有的CI和CD模型。唯一例外是METR-LA，主要因为STID和Crossformer利用了CPiRi未使用的额外假期特征。至关重要的是，CPiRi以大幅度优势超越了所有大型预训练基线（如在SD数据集上WAPE相对降低>12%），验证了其解耦设计相比庞大单体架构能更好地处理有限数据和弱空间信号。

#### 通道打乱脆弱性分析

![Table 2: 通道打乱脆弱性分析](https://internal-api-drive-stream.feishu.cn/space/api/box/stream/download/authcode/?code=N2UzNWY4YzFkODEwNTc3ODdjNDY0ZTI3N2JhNTc3YTVfYTE1MTI2ZGFlNDNlODI5NzA1Zjk0Zjk3YzU0ZjNmZDFfSUQ6NzYzMzY4OTYyODI0MzU2MTY1MV8xNzc5MjQ0MTE5OjE3NzkyNDc3MTlfVjM)

表2暴露了主流CD模型在处理打乱通道时的关键缺陷。在仅测试时打乱通道的设定下，未经置换增强训练的CD模型表现出灾难性的性能退化，例如Informer和STID的WAPE误差增加分别超过 **400%** 和 **235%**。这种脆弱性源于结构上对通道顺序的依赖（如固定的位置编码），促使模型记忆索引而非进行基于内容的推理。

#### CPiRi的鲁棒性优势

CPiRi在训练和测试时均使用或未使用置换增强的场景下，都展现出稳定的性能（表2），在标准评估和打乱评估之间仅存在微小偏差（所有数据集上$\Delta$WAPE < 0.25%）。论文特别指出，iTransformer虽然通过在每层内部进行时空多头注意力实现了CPI，但其计算耦合了时间和通道维度，计算复杂度约 $O((T\times C)^{2})$。而CPiRi通过解耦，将时序信息压缩为"最后一个Token表示"，然后在其上进行单次 $O(C^{2})$ 的空间注意力，实现了更强的鲁棒性和更高的效率。

#### 渐进式置换鲁棒性

![Table 3: 渐进式置换鲁棒性](https://internal-api-drive-stream.feishu.cn/space/api/box/stream/download/authcode/?code=YmRkYzI2NTNkMDdiZjg2YjI4MTRmYzE2YmU3M2FiNTRfN2NkMzQ0MGNiODEzZmVlZGQwYTk3NzE0OTI4NmFkZGFfSUQ6NzYzMzY4OTYyODAzMzU4NDMyM18xNzc5MjQ0MTE5OjE3NzkyNDc3MTlfVjM)

表3通过在不同比例（25%， 50%， 75%， 100%）下随机打乱通道，量化了模型的渐进式退化。CD模型（如Informer, STID）随着打乱率增加，性能渐进崩溃（WAPE恶化>100%）。相比之下，CPiRi在**所有打乱强度下的预测质量几乎完全不变**（如在PEMS-08上WAPE稳定在9.43%）。这确立了通道打乱应作为动态真实世界部署的必要诊断。退化模式与跨通道相关性的强度更相关，而非单纯的通道数量。

### 消融研究

#### 框架核心组件

![Table 4: 消融研究](https://internal-api-drive-stream.feishu.cn/space/api/box/stream/download/authcode/?code=ZTc1MzE2ZWVlY2UyODYzMzIxZjUwZjM3ODgwNDU1ZWVfZDcxNDQ4NDdjZjgyMWQyYmFiN2FhNDA5YmU4Zjc0ZjZfSUQ6NzYzMzY4OTYyOTM1MjAzNzU2N18xNzc5MjQ0MTE5OjE3NzkyNDc3MTlfVjM)

表4验证了两大核心贡献。

- **时空解耦**: 移除解耦（`w/o spatial-temporal decouple`），即微调解码器，导致性能下降，证实了冻结编码器能保留预训练鲁棒先验，防止过拟合数据集特定偏倚。
- **正则化策略**: 移除通道打乱策略（`w/o regularization strategy`），性能一致下降，证明它是一个强大的正则化器，强制模型学习内容驱动的关系。

#### 编码器变体与微调

- **无预训练权重**: 移除Sundial预训练权重（保留架构），模型直接崩溃，反证高质量时序先验对基于内容的关系推理不可或缺。
- **更小的从头训练编码器**: 用3层Transformer替换12层Sundial并从头训练，效果落后于CPiRi，强调了强大冻结编码器的关键作用。
- **使用其他冻结编码器**: 替换为Chronos-2 (120M参数)后性能不佳，甚至不如3层版本，因为其设计针对短预测窗口（64步），表示迁移到长窗口失败。
- **后期微调**: 在最后10个epoch解冻编码器微调，虽少数数据集略有提升，但训练显存暴增约5倍，且UMAP可视化显示通道表示可分离性降低，暗示过拟合单个数据集，削弱了面向CPI的解耦。

#### 模型设计

- **移除空间模块**: 完全取消空间模块（`w/o spatial module`），模型退化为纯CI预测器，性能灾难性暴跌，无可辩驳地证明显式跨通道关系建模对达到SOTA精度至关重要。
- **替换池化方式**: 将最后的Token预测替换为所有Token平均池化（`w/ mean pooling`），性能出现显著下降，验证了下一Token预测设计的有效性。

#### 数据稀缺下的泛化能力

![Figure 4: 数据稀缺下的泛化](https://internal-api-drive-stream.feishu.cn/space/api/box/stream/download/authcode/?code=MDI4ZjRjNzNmMzE4ZDI2ZjVjMTRiNjRmNDBjZDA0NDdfNDhhMDk2NGRiODk4ZmM1ODVjOWExY2UwZGYwZDhlYjRfSUQ6NzYzMzY4OTYyOTQyMTY2OTU4MV8xNzc5MjQ0MTE5OjE3NzkyNDc3MTlfVjM)

如图4所示，CPiRi在仅使用**部分可用通道**（25%， 50%， 75%）训练，却**在完整通道集上测试**时，展现出对未见通道的强归纳泛化能力。尤其值得注意的是，仅用25%通道训练，训练时间减少70%，精度仅下降约2%。在低数据比例下，有无正则化策略的性能差距越来越大，证实了正则化策略对于在数据稀缺的挑战性条件下学习鲁棒、可泛化的关系推理至关重要。

### 探索性研究

#### 可扩展性与效率分析

![Table 5 & 6: 可扩展性与效率分析](https://internal-api-drive-stream.feishu.cn/space/api/box/stream/download/authcode/?code=MGRlZWRlNDZiMmQ0OTM1ODYyNjA3M2RjY2M4YTc1ZGRfZTdmYzUwMjY1ZTk1NTQ4ZGI4ZmUxMzBjZDllYzZiM2ZfSUQ6NzYzMzY4OTYyOTQzMTY5NjU2NV8xNzc5MjQ0MTE5OjE3NzkyNDc3MTlfVjM)

![Table 6: 复杂度分析](https://internal-api-drive-stream.feishu.cn/space/api/box/stream/download/authcode/?code=M2IxNjg0MTYwMWE3ODI1MGFmNDgwMTBhZTFiM2QwYmJfNDVlMDdjMjY4NTY4MDVmZWYyMDIzOGJhMThmMTM1MWVfSUQ6NzYzMzY4OTYyNTgzNjczNTY5MV8xNzc5MjQ0MTE5OjE3NzkyNDc3MTlfVjM)

CPiRi在多达8,600个通道的大规模基准上（表5）仍能提供一致的增益，证实了其实用可扩展性。表6的复杂度分析表明，其解耦设计复杂度为 $O(C^{2}+T^{2})$，远优于Timer-XL的 $O((T\times C)^{2})$。在实际推理中，CPiRi（0.41秒/8GB显存）以极小的开销实现了比Sundial（0.40秒/5.17GB）更强的性能，而Timer-XL在同等设置下需75.68GB显存。对比同样实现CPI的iTransformer，CPiRi的显存需求也大幅降低，因其避免了多层内的高代价时空聚合。

#### 定性分析

![Figure 5: UMAP可视化](https://internal-api-drive-stream.feishu.cn/space/api/box/stream/download/authcode/?code=YjEwZjNjNzY0MjViODBkYzRkNmEwNjZkYWQ3ZWEwNWZfOWVmZTM2NjcwOWQ1MDhmMjkzMzIzNjkxN2ZlZmUzYTJfSUQ6NzYzMzY4OTYyOTA3NzgwMjE2NF8xNzc5MjQ0MTE5OjE3NzkyNDc3MTlfVjM)

![Figure 6: 微调后UMAP可视化](https://internal-api-drive-stream.feishu.cn/space/api/box/stream/download/authcode/?code=NzExM2Q3Nzg1ZjZhZDc1ZGRmMjdjYTM3NjJjNWJjNDJfYjIwOTQ2ZDc3ZTE2MGNmNTE0NmYzMmM1NWVjZmEyZWNfSUQ6NzYzMzY4OTYyOTQzMTY4MDE4MV8xNzc5MjQ0MTE5OjE3NzkyNDc3MTlfVjM)

通过UMAP可视化（图5），相比原始的Sundial嵌入，CPiRi输出的通道表示在不同随机排列下的几何结构几乎相同，且聚类可分离性明显更优。这直观说明了置换等变的空间注意力加上通道打乱正则，确实学到了基于内容、顺序无关且语义更清晰的关系。图6显示微调后的表示变得过于紧致且通道间难以分离，印证了其过拟合和表示崩塌的风险。

## 总结

### 核心贡献与设计原则

本论文提出了**CPiRi**框架，成功地将通道独立（CI）和通道依赖（CD）两种范式的优势协同整合。其设计基于两大基本原则：

1. **彻底的时空解耦 (Radical Spatio-Temporal Decoupling)**：

   - **架构实现**：利用一个**冻结的单变量基础模型（Sundial）** 作为编码器，为每个通道独立提取鲁棒的时间特征。然后，由一个**轻量级、可训练的空间模块**（Transformer编码器块）对这些特征进行处理，学习跨通道交互。
   - **核心优势**：此设计分离了时序学习与关系推理，使模型能继承CI模型的鲁棒性、抗噪性和高效性，同时显式捕获CD模型的跨通道依赖，避免了过去庞大单体架构高昂的训练成本。
2. **置换不变性正则化策略 (Permutation-Invariant Regularization Strategy)**：

   - **训练实现**：在训练过程中**动态打乱通道顺序**，迫使空间模块无法依赖位置索引，只能基于时间特征向量的内在语义内容来识别通道间关系。
   - **隐喻与效果**：此策略如同一种**元学习**，迫使模型掌握一种可泛化的"关系推理元技能"，从记忆静态相关性转变为学习内容驱动的可泛化关系，不仅提升了数据多样性，还改善了通道的可辨别性。

### 实验验证与关键特性

通过在多个基准上的广泛实验，CPiRi展现了以下卓越特性：

- **SOTA预测精度**：在多个基准数据集上取得了最先进的预测精度。
- **克服核心缺陷**：完全克服了复杂CD模型因过拟合位置伪影而导致的脆弱性，这一关键缺陷由**通道打乱测试**所揭示。
- **强归纳泛化能力**：即使仅用**50%的通道**进行训练，也能对未见过的通道展现出强大的归纳泛化能力。
- **低数据鲁棒性**：在低数据比例场景下，其正则化策略能有效防止模型对稀疏关系模式过拟合，鲁棒性优势尤为突出。
- **实用可扩展性**：在大规模数据上（多达8600通道）依然保持高效，在维持高精度的同时兼顾了实用效率。

### 局限性与未来工作

论文也客观讨论了CPiRi的局限性及未来方向：

- **静态融合机制**：当前架构中，时间模块与空间模块的结合方式是静态的。这在面对**突变趋势**时可能反应不足。
- **未来探索方向**：

  - **动态融合机制**：开发自适应交互协议，使模型能动态地、更灵敏地响应波动模式。
  - **融合外部非结构化信息**：一个更宏大的前沿是超越纯粹的内生信号，在因果推理框架下整合外部非结构化信息（如新闻事件、政策变化），以增强真实世界应用价值，迈向超越内生建模的研究。
