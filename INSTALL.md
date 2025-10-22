# 安装指南

## 问题说明

如果您在Windows系统上使用Python 3.14遇到编译错误（numpy、pyarrow等），这是因为这些包需要C编译器，但您的系统没有安装。

## 推荐解决方案

### 方案1: 使用Python 3.11或3.12（强烈推荐）

Python 3.14太新，很多包还没有预编译的wheel。建议使用Python 3.11或3.12：

```bash
# 1. 下载并安装Python 3.11或3.12
# 从 https://www.python.org/downloads/ 下载

# 2. 创建虚拟环境
cd c:\Users\lvcho\Desktop\RAGAS
python -m venv venv

# 3. 激活虚拟环境
venv\Scripts\activate

# 4. 升级pip
python -m pip install --upgrade pip

# 5. 安装各模块依赖
cd LocalRAG
pip install -r requirements.txt

cd ..\DataInit
pip install -r requirements.txt

cd ..\RAGASTest
pip install -r requirements.txt
```

### 方案2: 使用Conda（推荐）

Conda会自动处理编译问题：

```bash
# 1. 安装Miniconda或Anaconda
# 从 https://docs.conda.io/en/latest/miniconda.html 下载

# 2. 创建环境
conda create -n ragas python=3.11
conda activate ragas

# 3. 安装依赖
cd c:\Users\lvcho\Desktop\RAGAS\LocalRAG
pip install -r requirements.txt

cd ..\DataInit
pip install -r requirements.txt

cd ..\RAGASTest
pip install -r requirements.txt
```

### 方案3: 继续使用Python 3.14（不推荐）

如果必须使用Python 3.14，需要安装Visual Studio Build Tools：

1. 下载 [Visual Studio Build Tools](https://visualstudio.microsoft.com/downloads/)
2. 安装时选择"使用C++的桌面开发"
3. 重新运行pip install

## 简化版安装（LocalRAG模块）

LocalRAG模块已经移除了langchain依赖，安装更简单：

```bash
cd LocalRAG
pip install -r requirements.txt
```

只需要这些包：
- openai
- python-dotenv
- lancedb
- pypdf
- docx2txt

## 使用国内镜像加速

如果下载速度慢，可以使用清华镜像：

```bash
pip install -r requirements.txt -i https://pypi.tuna.tsinghua.edu.cn/simple
```

## 验证安装

### 测试LocalRAG

```bash
cd LocalRAG
python -c "import lancedb; import openai; print('安装成功！')"
```

### 测试DataInit

```bash
cd DataInit
python -c "import openai; print('安装成功！')"
```

### 测试RAGASTest

```bash
cd RAGASTest
python -c "import ragas; print('安装成功！')"
```

## 常见问题

### Q: 为什么会有编译错误？
A: 某些Python包（如numpy、pyarrow）需要从源码编译，需要C编译器。使用Python 3.11/3.12可以避免这个问题。

### Q: 我应该使用哪个Python版本？
A: 推荐Python 3.11或3.12，这些版本有最好的包支持。

### Q: 可以只安装一个模块吗？
A: 可以！三个模块完全独立，可以只安装需要的模块。

### Q: LocalRAG为什么移除了langchain？
A: 为了简化依赖，避免编译问题。现在直接使用OpenAI API，功能完全相同。

## 最小化安装

如果只想快速测试，可以只安装LocalRAG和DataInit：

```bash
# LocalRAG - 最简单
cd LocalRAG
pip install openai python-dotenv lancedb pypdf docx2txt

# DataInit - 不依赖RAG
cd DataInit
pip install openai python-dotenv requests tqdm
```

## 下一步

安装完成后，请参考各模块的README.md文件：
- `LocalRAG/README.md` - 向量数据库使用说明
- `DataInit/README.md` - 测试数据生成说明
- `RAGASTest/README.md` - 评估系统使用说明
