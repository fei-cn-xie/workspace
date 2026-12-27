import torchvision
from torch.utils.data import DataLoader
from torch import nn
import torch

# 1. 准备数据集
train_data = torchvision.datasets.CIFAR10("tudui/dataset/cifar10", train=True, transform=torchvision.transforms.ToTensor(), download=False)

test_data = torchvision.datasets.CIFAR10("tudui/dataset/cifar10", train=False, transform=torchvision.transforms.ToTensor(), download=False)

print(f"trian data size = {len(train_data)}")
print(f"test_data size = {len(test_data)}")


# 2. 加载数据集
train_dataloader = DataLoader(train_data, batch_size=64) # batch_size=64 表示：每次从 train_data 中取出 64 个样本打包成一个 batch，作为一个整体送进模型训练。
test_dataloader = DataLoader(test_data, batch_size=64)

# 3. 搭建神经网络
class DemoModel(nn.Module):
    def __init__(self):
        super().__init__()
        self.model = nn.Sequential(
            nn.Conv2d(3,  # in_channels	输入通道数
                      32, # out_channels	输出通道数
                      5,  # kernel_size	卷积核大小
                      1,  # stride	步长
                      2   # padding	填充
                    ),
            nn.MaxPool2d(2), # kernel_size=2, # 二维最大池化：用 2×2 的窗口在特征图上滑动，每个窗口取最大值作为输出，把特征图的高和宽各缩小一半。 它没有可学习参数，只做下采样。
            nn.Conv2d(32,  # in_channels	输入通道数
                      32, # out_channels	输出通道数 
                        5,  # kernel_size	卷积核大小
                        1,  # stride	步长
                        2   # padding	填充
                    ),
            nn.MaxPool2d(2), # kernel_size=2, # 二维最大池化：用 2×2 的窗口在特征图上滑动，每个窗口取最大值作为输出，把特征图的高和宽各缩小一半。 它没有可学习参数，只做下采样。
            nn.Conv2d(32,  # in_channels	输入通道数
                        64, # out_channels	输出通道数 
                            5,  # kernel_size	卷积核大小
                            1,  # stride	步长
                            2   # padding	填充
                        ),
            nn.MaxPool2d(2), # kernel_size=2, # 二维最大池化：用 2×2 的窗口在特征图上滑动，每个窗口取最大值作为输出，把特征图的高和宽各缩小一半。 它没有可学习参数，只做下采样。
            nn.Flatten(), # 将多维输入一维化，常用于卷积层到全连接层的过渡。
            nn.Linear(64 * 4 * 4, 64), # 全连接层：输入特征数 = 64 * 4 * 4，输出特征数 = 64
            nn.Linear(64, 10) # 全连接层：输入特征数 = 64，输出特征数 = 10
        )

    def forward(self, x):
        x = self.model(x)
        return x



# 4. 创建模型实例
demo_model = DemoModel()

# 5. 损失函数

loss_fn = nn.CrossEntropyLoss() # 交叉熵损失函数，常用于多分类问题。


# 6. 优化器
optimizer = torch.optim.SGD(demo_model.parameters(), lr=0.01) # 随机梯度下降优化器，学习率为 0.01。


# 7. 设置训练网络的一些参数

total_train_step = 0 # 训练的总步数，初始为 0，每训练一个 batch 就加 1。
total_test_step = 0 # 测试的总步数，初始为 0，每测试一个 batch 就加 1。
epoch = 10 # 训练轮数为 10。

# 8. 开始训练

# 添加 tensorboard 记录训练过程
writer = torch.utils.tensorboard.SummaryWriter("tudui/train_logs")

for i in range(epoch):
    print(f"-------------------第 {i+1} 轮训练开始-------------------")
    # 训练步骤开始
    demo_model.train() # 将模型设置为训练模式，启用 BatchNorm 和 Dropout。
    for data in train_dataloader:
        imgs, targets = data
        outputs = demo_model(imgs)
        loss = loss_fn(outputs, targets)

        optimizer.zero_grad() # 梯度清零
        loss.backward() # 反向传播计算梯度
        optimizer.step() # 更新参数

        total_train_step += 1
        if total_train_step % 100 == 0:
            print(f"训练次数: {total_train_step}, Loss: {loss.item()}")
            writer.add_scalar("Loss", loss.item(), total_train_step)

    # 测试步骤开始
    demo_model.eval() # 将模型设置为评估模式，禁用 BatchNorm 和 Dropout。
    total_test_loss = 0
    total_accuracy = 0
    with torch.no_grad(): # 在测试阶段不需要计算梯度，节省内存和计算资源。
        for data in test_dataloader:
            imgs, targets = data
            outputs = demo_model(imgs)
            loss = loss_fn(outputs, targets)
            total_test_loss += loss.item()
            accuracy = (outputs.argmax(1) == targets).sum() # 计算预测正确的样本数
            total_accuracy += accuracy

    print(f"整体测试集上的Loss: {total_test_loss}")
    print(f"整体测试集上的正确率: {total_accuracy / len(test_data)}")
    writer.add_scalar("Test Loss", total_test_loss, total_test_step)
    toal_test_step += 1

    torch.save(demo_model.state_dict(), f"tudui/model_save/demo_model_{i}.pth") # 保存模型参数

    


# 使用显卡训练（AMD ROCm）
if torch.cuda.is_available():
    device = torch.device("cuda") # 将模型和数据移动到 GPU 上进行训练
    demo_model = demo_model.to(device)
    print(f"Using device: {device}")



