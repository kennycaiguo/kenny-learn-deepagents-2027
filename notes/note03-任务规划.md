## 1.写了第一个deepagent程序后，你可能觉得deepagents和langchain基本一样，没有什么特别，其实不是的

![image-20261223151847116](./note03-任务规划.assets/image-20261223151847116.png)

## 2.智能体为什么需要任务规划？

### 2.1核心定义

![image-20261223152231799](./note03-任务规划.assets/image-20261223152231799.png)

### 2.2 简单任务与复杂任务

![image-20261223152310131](./note03-任务规划.assets/image-20261223152310131.png)

### 2.3 缺乏规划的四大困境

![image-20261223152421915](./note03-任务规划.assets/image-20261223152421915.png)

## 3.DeepAgent任务规划的实现机制

### 3.1现象验证，从代码到langsmith

![image-20261223152818859](./note03-任务规划.assets/image-20261223152818859.png)

### 需要注意的是deepagent0.7以上的版本默认不开启任务规划，需要通过TodoListMiddleware中间件来开启

### 3.2 核心工具write_todos

![image-20261223195315590](./note03-任务规划.assets/image-20261223195315590.png)

通过TodoListMiddleware(system_prompt="你是一个善于拆分任务的助手，对应任何任务都会进行拆分。")来开启

![image-20261223185948583](./note03-任务规划.assets/image-20261223185948583.png)

### 3.3.执行原理全链路

![image-20261223185801983](./note03-任务规划.assets/image-20261223185801983.png)

### 3.4任务的数据结构

![image-20261223195645553](./note03-任务规划.assets/image-20261223195645553.png)

### 3.5 三种状态

![image-20261223195734003](./note03-任务规划.assets/image-20261223195734003.png)