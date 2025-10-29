# MinIO操作工具

这是一个基于Python的MinIO对象存储操作工具，提供了命令行界面来与MinIO服务器进行交互，包括文件的读取、写入、列出存储桶内容以及上传整个文件夹等功能。

## 功能特性

- 命令行界面，支持所有操作通过命令行参数进行配置
- 可自定义MinIO服务器连接参数（地址、端口、认证信息等）
- 流式读取MinIO中的文件，支持输出到文件或标准输出
- 流式写入文件到MinIO，支持从文件、命令行参数或标准输入读取内容
- 列出存储桶中的所有对象及其详细信息
- 上传整个文件夹到MinIO，自动保持原始目录结构

## 安装依赖

本工具依赖于minio Python客户端库，您可以使用pip安装：

```bash
pip install minio -i http://mirrors.aliyun.com/pypi/simple/ --trusted-host mirrors.aliyun.com
```
## 如果安装minIO 失败，可能需要安装的依赖
```bash
# 安装编译器和基本开发工具
sudo yum groupinstall "Development Tools"

# 安装libffi及其开发文件
sudo yum install libffi-devel

# 安装其他可能需要的依赖库
sudo yum install gcc openssl-devel bzip2-devel libffi-devel

pip3 install setuptools_scm==6.4.2 -i http://mirrors.aliyun.com/pypi/simple/ --trusted-host mirrors.aliyun.com

pip3 install minio==0.0.1 -i http://mirrors.aliyun.com/pypi/simple/ --trusted-host mirrors.aliyun.com

python3 -m pip install --upgrade --force-reinstall pip -i http://mirrors.aliyun.com/pypi/simple/ --trusted-host mirrors.aliyun.com

pip3 install --no-build-isolation mino  -i http://mirrors.aliyun.com/pypi/simple/ --trusted-host mirrors.aliyun.com
```

## 命令行使用方法

### 基本语法

```bash
python minioOp.py [全局选项] <命令> [命令选项]
```

### 全局选项

全局选项用于配置MinIO服务器连接信息：

```
--endpoint ENDPOINT    MinIO服务器地址和端口 (默认: 172.16.9.21:9000)
--access-key KEY       MinIO访问密钥 (默认: admin)
--secret-key SECRET    MinIO密钥密码 (默认: admin@2025)
--secure               使用HTTPS连接 (默认: 使用HTTP)
```

### 可用命令

#### 1. read - 读取MinIO中的文件

```
python minioOp.py read --bucket BUCKET --object OBJECT [--output OUTPUT]
```

参数：
- `--bucket, -b BUCKET`: 存储桶名称（必需）
- `--object, -o OBJECT`: 文件在存储桶中的路径（必需）
- `--output OUTPUT`: 输出文件路径，默认为标准输出

示例：
```bash
# 读取文件并显示在控制台
python minioOp.py read --bucket test --object document.txt

# 读取文件并保存到本地
python minioOp.py read --bucket test --object document.txt --output local_copy.txt
```

#### 2. write - 写入文件到MinIO

```
python minioOp.py write --bucket BUCKET --object OBJECT [--input INPUT | --content CONTENT]
```

参数：
- `--bucket, -b BUCKET`: 存储桶名称（必需）
- `--object, -o OBJECT`: 文件在存储桶中的路径（必需）
- `--input, -i INPUT`: 输入文件路径，默认为标准输入
- `--content CONTENT`: 直接提供的文件内容，与--input二选一

示例：
```bash
# 从本地文件上传
python minioOp.py write --bucket test --object new_file.txt --input local_file.txt

# 直接提供内容上传
python minioOp.py write --bucket test --object hello.txt --content "Hello MinIO!"

# 从标准输入上传
echo "Content from stdin" | python minioOp.py write --bucket test --object stdin.txt
```

#### 3. list - 列出存储桶中的所有对象

```
python minioOp.py list --bucket BUCKET
```

参数：
- `--bucket, -b BUCKET`: 存储桶名称（必需）

示例：
```bash
# 列出存储桶中的所有对象
python minioOp.py list --bucket test
```

#### 4. upload - 上传整个文件夹到MinIO

```
python minioOp.py upload --folder FOLDER --bucket BUCKET
```

参数：
- `--folder, -f FOLDER`: 本地文件夹路径（必需）
- `--bucket, -b BUCKET`: MinIO存储桶名称（必需）

示例：
```bash
# 上传整个文件夹
python minioOp.py upload --folder ./local_folder --bucket test
```

## Python API使用方法

除了命令行界面外，您也可以在Python代码中直接使用本工具提供的函数：

### 初始化客户端

```python
from minioOp import get_minio_client

# 使用默认配置
client = get_minio_client()

# 自定义配置
client = get_minio_client(
    endpoint="minio.example.com:9000",
    access_key="your_access_key",
    secret_key="your_secret_key",
    secure=True
)
```

### 读取文件

```python
file_stream = minio_read("test_bucket", "path/to/file.txt")
if file_stream:
    content = file_stream.getvalue().decode('utf-8')
    print(content)
```

### 写入文件

```python
success = minio_write("test_bucket", "path/to/new_file.txt", "File content")
if success:
    print("文件写入成功")
```

### 列出存储桶内容

```python
list("test_bucket")
```

### 上传文件夹

```python
upload_folder_to_minio("./local_folder", "test_bucket")
```

## 注意事项

1. 请确保MinIO服务器地址、访问密钥和密钥密码正确
2. 默认使用HTTP连接，如需使用HTTPS请使用`--secure`参数
3. 上传文件夹时，会自动创建不存在的存储桶
4. 所有操作都包含了异常处理，失败时会打印错误信息
5. 对于大文件，工具使用流式处理，以节省内存

## 故障排除

- 如果连接失败，请检查网络连接和MinIO服务器地址
- 如果认证失败，请确认访问密钥和密钥密码是否正确
- 如果上传/下载失败，请检查文件权限和存储桶权限设置
- 如果遇到编码问题，请确保使用正确的字符编码（默认UTF-8）

## 许可证

本项目采用MIT许可证。