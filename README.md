# MinIO操作工具

这是一个基于Python的MinIO对象存储操作工具，提供了简单易用的接口来与MinIO服务器进行交互，包括文件的读取、写入、列出存储桶内容以及上传整个文件夹等功能。

## 功能特性

- 初始化MinIO客户端连接
- 流式读取MinIO中的文件
- 流式写入文件到MinIO
- 列出存储桶中的所有对象
- 上传整个文件夹到MinIO，保持目录结构

## 安装依赖

本工具依赖于minio Python客户端库，您可以使用pip安装：

```bash
pip install minio
```

## 使用方法

### 配置MinIO连接

在使用前，需要先配置MinIO服务器的连接信息，包括服务器地址、访问密钥和密钥密码：

```python
client = Minio(
    "172.16.9.21:9000",  # MinIO服务器地址
    access_key="*",  # 访问密钥
    secret_key="*",  # 密钥密码
    secure=False  # 使用HTTP连接
)
```

### 读取文件

从MinIO存储桶中读取文件内容：

```python
def minio_read(bucket_name, object_name):
    # 从MinIO获取对象并返回内存文件流
    # 参数：
    #   bucket_name: 存储桶名称
    #   object_name: 文件在存储桶中的路径
    # 返回值：
    #   BytesIO对象: 成功时返回包含文件内容的内存文件流
    #   None: 读取失败时返回None
```

### 写入文件

将内容写入到MinIO存储桶中的指定文件：

```python
def minio_write(bucket_name, object_name, content):
    # 将内容写入到MinIO存储桶
    # 参数：
    #   bucket_name: 存储桶名称
    #   object_name: 文件在存储桶中的路径
    #   content: 要写入的内容（字符串或字节流）
    # 返回值：
    #   bool: 成功返回True，失败返回False
```

### 列出存储桶内容

列出指定存储桶中的所有对象：

```python
def list(bucket_name):
    # 列出并打印存储桶中所有对象的信息
    # 参数：
    #   bucket_name: 存储桶名称
```

### 上传文件夹

上传整个本地文件夹到MinIO，保持原始目录结构：

```python
def upload_folder_to_minio(folder_path, bucket_name):
    # 上传整个文件夹到MinIO
    # 参数：
    #   folder_path: 本地文件夹路径
    #   bucket_name: MinIO存储桶名称
```

## 使用示例

### 列出存储桶内容

```python
bucket_name = "test"
list(bucket_name)  # 列出test存储桶中的所有对象
```

### 读取文件内容

```python
bucket_name = "test"
object_name = "document.txt"
file_stream = minio_read(bucket_name, object_name)
if file_stream:
    content = file_stream.getvalue().decode('utf-8')
    print(f"文件内容: {content[:100]}...")  # 打印文件前100个字符
```

### 写入文件

```python
success = minio_write("labeled", "test/document.txt", "Hello MinIO!")
if success:
    print("文件写入成功")
```

### 上传整个文件夹

```python
upload_folder_to_minio(
    folder_path="pkpm",  # 本地文件夹路径
    bucket_name="daoluyuan"  # 目标存储桶名称
)
```

## 注意事项

1. 请确保MinIO服务器地址、访问密钥和密钥密码正确
2. 默认使用HTTP连接（`secure=False`），如需使用HTTPS请设置为`True`
3. 上传文件夹时，会自动创建不存在的存储桶
4. 所有操作都包含了异常处理，失败时会打印错误信息

## 故障排除

- 如果连接失败，请检查网络连接和MinIO服务器地址
- 如果认证失败，请确认访问密钥和密钥密码是否正确
- 如果上传/下载失败，请检查文件权限和存储桶权限设置

## 许可证

本项目采用MIT许可证。