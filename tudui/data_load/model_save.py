
import torchvision
import torch

vgg16 = torchvision.models.vgg16()

# 保存方式1 : 模型结构 + 模型参数
torch.save(vgg16, "vgg16_mothod1.pth")


# 加载方式1
model = torch.load("vgg16_mothod1.pth", weights_only=False)
print(model)

#####################

# 保存方式 2 ： 模型参数 （官方推荐）

torch.save(vgg16.state_dict(), "vgg16_method2.pth")


# 加载方式，需要提前构建网络模型
state_dict = torch.load("vgg16_method2.pth") # 只能加载到参数，没有网络结构

model2 = vgg16.load_state_dict(state_dict) # 以vgg16结构装载参数
print(model2)


## 自定义模型保存
print("===============================")
from torch import nn
class ModelDemo(nn.Module):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.conv1 = nn.Conv2d(3, 64, kernel_size=3)

    def forward(self, x):
        x = self.conv1(x)
        return x

demo = ModelDemo()
x = torch.randn(1, 3, 32, 32)
print(demo.forward(x))
print("=#########################")
print(demo)
torch.save(demo.state_dict(), "demoModel.pth")