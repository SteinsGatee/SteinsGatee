[![Akuya · 未来道具研究所 · AI、电商、游戏](./lab.svg)](https://steinsgatee.github.io/)

我是 **Akuya**，在上海研究 AI、电商和游戏。我会拆开一个开源项目，改动其中一个机制，再做个能亲手验证的实验。

**[我的知识库 · 100 篇笔记](https://steinsgatee.github.io/akuya-knowledge/)**　·　[世界线观测站](https://steinsgatee.github.io/)　·　[开发实验报告](https://steinsgatee.github.io/posts/)　·　[RSS](https://steinsgatee.github.io/index.xml)

## Agent 开源实践

[跟着知识库做 23 道实操题](https://steinsgatee.github.io/akuya-knowledge/#agent-labs)　·　[对照 4 个小模型的 128 次工具选择](https://steinsgatee.github.io/agent-learning/agent-dojo/clinic.html)　·　[笔记配套代码](https://github.com/SteinsGatee/akuya-code-lab/tree/main/projects)

<p align="center">
  <a href="https://steinsgatee.github.io/agent-learning/daymark-agent/"><img width="32%" src="https://raw.githubusercontent.com/SteinsGatee/agent-learning/main/docs/daymark-agent/preview.png" alt="Daymark 个人助理"></a>
  <a href="https://steinsgatee.github.io/agent-learning/crew-lab/"><img width="32%" src="https://raw.githubusercontent.com/SteinsGatee/agent-learning/main/docs/crew-lab/preview.png" alt="Crew Lab 多 Agent 协作"></a>
  <a href="https://steinsgatee.github.io/agent-learning/agent-dojo/"><img width="32%" src="https://raw.githubusercontent.com/SteinsGatee/agent-learning/main/docs/agent-dojo/preview.png" alt="Agent Dojo 动手学 Agent"></a>
</p>

**[Daymark](https://steinsgatee.github.io/agent-learning/daymark-agent/)**　把 nanobot 的记忆与会话机制带进浏览器。从笔记找原文，确认待办，再排进空档。 [源码与对照](https://github.com/SteinsGatee/agent-learning/tree/main/docs/daymark-agent)

**[Crew Lab](https://steinsgatee.github.io/agent-learning/crew-lab/)**　用 LangGraph 组织并行审校。两份周报的订单数对不上时，可以逐条查证、退回和重跑。 [源码与对照](https://github.com/SteinsGatee/agent-learning/tree/main/docs/crew-lab)

**[Agent Dojo](https://steinsgatee.github.io/agent-learning/agent-dojo/)**　把 learn-claude-code 改成六个实训。先让 Agent 说错库存，再修好它的工具调用。 [源码与对照](https://github.com/SteinsGatee/agent-learning/tree/main/docs/agent-dojo)

**[Agent Atelier](https://steinsgatee.github.io/agent-learning/agent-atelier/)**　在 Mac 上给同一份 Qwen3 训练三套 LoRA。可以逐步对照协作、个人助理和规则改进的执行结果，查看改动为什么被保留或撤回。 [训练代码](https://github.com/SteinsGatee/agent-learning/tree/main/agent-tuning)

## 电商与游戏研发

<p align="center">
  <a href="https://steinsgatee.github.io/shelf-pilot/"><img width="32%" src="https://raw.githubusercontent.com/SteinsGatee/shelf-pilot/main/preview.png" alt="Shelf Pilot 电商经营台"></a>
  <a href="https://steinsgatee.github.io/rollback-lab/"><img width="32%" src="https://raw.githubusercontent.com/SteinsGatee/rollback-lab/main/preview.png" alt="Rollback Lab 对战回滚与网络时间轴"></a>
  <a href="https://steinsgatee.github.io/puzzle-foundry/"><img width="32%" src="https://raw.githubusercontent.com/SteinsGatee/puzzle-foundry/main/preview.png" alt="Puzzle Foundry 可解关卡生成与编辑"></a>
</p>

**[Shelf Pilot](https://steinsgatee.github.io/shelf-pilot/)**　从 53.6 万条历史商品明细查净额、冲销和共购。交给 Crew Lab 审校，再用 Daymark 排程。支持本机模型和 MCP。 [源码](https://github.com/SteinsGatee/shelf-pilot)

**[Rollback Lab](https://steinsgatee.github.io/rollback-lab/)**　打一局机甲对战，给录像加上延迟和丢包，逐帧看预测如何被纠正。 [源码](https://github.com/SteinsGatee/rollback-lab)

**[Puzzle Foundry](https://steinsgatee.github.io/puzzle-foundry/)**　生成推箱关卡，移动一堵墙，看 A* 如何识别死锁、验证最少推动次数。 [源码](https://github.com/SteinsGatee/puzzle-foundry)

**[实验笔记 · 多投 230 元，为什么全店反而少赚 271.51 元？](./docs/2026-12-29-代表作/实验笔记.md)**　[打开模拟投放实验](https://steinsgatee.github.io/shelf-pilot/?mode=lab)

## 工具与笔记

- **AI**　[Crab](https://github.com/SteinsGatee/crab) 让多个 Agent 分工协作，用 [Trace Lens](https://steinsgatee.github.io/trace-lens/) 查慢调用，用 [Blind Pair](https://steinsgatee.github.io/blind-pair/) 盲评回答。
- **电商**　[SKU Matrix](https://steinsgatee.github.io/sku-matrix/) 生成货号和库存表，[Margin Lab](https://steinsgatee.github.io/margin-lab/) 算清折扣、运费和退款后的利润。
- **游戏**　[Save Diff](https://steinsgatee.github.io/save-diff/) 追踪存档变化，[Playcheck](https://github.com/SteinsGatee/playcheck) 检查发布包里缺失的资源。
- **桌面**　[有点绿](https://steinsgatee.github.io/YouDianLv/) 根据键鼠使用强度提醒你休息，开会时自动延后。

[十个 Agent 项目的实测手册](https://steinsgatee.github.io/agent-learning/)　·　[从零写一个 Coding Agent](https://steinsgatee.github.io/posts/coding-agent/)　·　[什么时候该停下来问人](https://steinsgatee.github.io/posts/human-in-the-loop/)
