# 抖音无水印下载器

适用于 Android Termux 的抖音视频/图片无水印下载工具。

## 功能特点

- 支持视频下载（无水印）
- 支持图文下载（多图）
- 自动保存到手机相册
- 纯 Python 实现，无需额外依赖

## 环境要求

- Android 设备
- [Termux](https://termux.com/) 终端
- Python 3.x
- 存储权限

## 安装步骤

### 1. 安装 Termux

从 F-Droid 下载安装 Termux（推荐）：
```bash
# 或使用 Google Play 版本（可能旧版）
```

### 2. 授予存储权限

打开 Termux，执行：
```bash
termux-setup-storage
```
在弹出的对话框中点击"允许"。

### 3. 安装 Python 和依赖

```bash
# 更新包管理器
pkg update && pkg upgrade -y

# 安装 Python
pkg install python -y

# 安装 requests 库
pip install requests
```

### 4. 下载脚本

```bash
# 克隆仓库
git clone https://github.com/3453954723/douyin-downloader.git

# 进入目录
cd douyin-downloader
```

## 使用方法

### 方式一：命令行传参

```bash
python douyin_downloader.py "分享链接"
```

### 方式二：交互式输入

```bash
python douyin_downloader.py
```
然后粘贴分享链接，按回车。

### 示例

```bash
# 从抖音 App 分享复制链接后
python douyin_downloader.py "https://v.douyin.com/xxx/"

# 或者直接运行后粘贴
python douyin_downloader.py
粘贴分享链接: https://v.douyin.com/xxx/
```

## 获取分享链接

1. 打开抖音 App
2. 找到要下载的视频
3. 点击右侧"分享"按钮
4. 点击"复制链接"
5. 粘贴到 Termux 中使用

## 文件保存位置

下载的文件自动保存到：
```
/storage/emulated/0/DCIM/Camera/
```

即手机相册目录，可在图库中直接查看。

## 常见问题

### Q: 提示"无法获取视频ID"？

A: 可能原因：
- 链接格式不正确
- 视频已被删除或设为私密
- 网络连接问题

### Q: 下载的视频有水印？

A: 脚本已自动去除水印，如果仍有水印可能是：
- 抖音接口更新，需要更新脚本
- 视频本身带有的创作者水印

### Q: 提示"Permission denied"？

A: 需要授予存储权限：
```bash
termux-setup-storage
```

### Q: 提示"Module not found: requests"？

A: 安装依赖：
```bash
pip install requests
```

## 快捷使用技巧

### 创建快捷命令

在 `~/.bashrc` 中添加别名：

```bash
echo 'alias dy="python ~/projects/douyin-downloader/douyin_downloader.py"' >> ~/.bashrc
source ~/.bashrc
```

之后可以直接使用：
```bash
dy "分享链接"
```

### 创建快捷方式（可选）

使用 Termux:Widget 创建桌面快捷方式，一键启动下载。

## 技术原理

1. 从分享链接解析出短链接
2. 请求短链接获取真实视频ID
3. 通过视频ID请求抖音接口获取无水印视频地址
4. 下载并保存到本地

## 注意事项

- 仅供个人学习和研究使用
- 请勿用于商业用途
- 尊重原创者版权，下载的内容仅供个人收藏

## 更新日志

### v2.0
- 修复视频地址解析问题
- 添加图文下载支持
- 优化错误提示

## License

MIT License

## 贡献

欢迎提交 Issue 和 Pull Request！

---

如果觉得有用，欢迎 Star ⭐
