from minio import Minio
from minio.error import S3Error
from io import BytesIO
from pathlib import Path
import os

# 初始化MinIO客户端连接
# 参数说明：
# - endpoint: MinIO服务器地址和端口
# - access_key: 访问密钥
# - secret_key: 密钥密码
# - secure: 是否使用HTTPS连接
client = Minio(
    "172.16.9.21:9000",  # MinIO服务器地址
    access_key="*",  # 访问密钥
    secret_key="*",  # 密钥密码
    secure=False  # 使用HTTP连接
)

# 流式读取MinIO中的文件
# 参数：
#   bucket_name: 存储桶名称
#   object_name: 文件在存储桶中的路径
# 返回值：
#   BytesIO对象: 成功时返回包含文件内容的内存文件流
#   None: 读取失败时返回None
def minio_read(bucket_name, object_name):
    try:
        # 从MinIO获取对象
        response = client.get_object(bucket_name, object_name)
        # 使用BytesIO创建内存文件对象，存储读取的内容
        file_stream = BytesIO(response.read())
        # 关闭响应并释放连接
        response.close()
        response.release_conn()
        return file_stream
    except Exception as e:
        # 捕获所有异常并打印错误信息
        print(f"读取错误: {e}")
        return None

# 流式写入文件到MinIO
# 参数：
#   bucket_name: 存储桶名称
#   object_name: 文件在存储桶中的路径
#   content: 要写入的内容（字符串或字节流）
# 返回值：
#   bool: 成功返回True，失败返回False
def minio_write(bucket_name, object_name, content):
    try:
        # 根据内容类型处理：如果是字符串则编码为UTF-8字节流
        file_stream = BytesIO(content.encode('utf-8') if isinstance(content, str) else content)
        # 上传对象到MinIO
        client.put_object(
            bucket_name,  # 目标存储桶
            object_name,  # 目标对象名称
            file_stream,  # 内容流
            length=file_stream.getbuffer().nbytes  # 内容长度
        )
        return True
    except Exception as e:
        # 捕获所有异常并打印错误信息
        print(f"写入错误: {e}")
        return False

# 列出指定存储桶中的所有对象
# 参数：
#   bucket_name: 存储桶名称
# 功能：打印存储桶中所有对象的名称、大小和最后修改时间
def list(bucket_name):
    print(f"列出桶中的所有对象:{bucket_name}")
    # 递归列出桶中的所有对象
    objects = client.list_objects(bucket_name, recursive=True)
    # 遍历对象并打印基本信息
    for obj in objects:
        print(f"Object name: {obj.object_name}")  # 对象名称
        print(f"Size: {obj.size} bytes")  # 对象大小（字节）
        print(f"Last modified: {obj.last_modified}")  # 最后修改时间


# 上传整个文件夹到MinIO，保持原始目录结构
# 参数：
#   folder_path: 本地文件夹路径
#   bucket_name: MinIO存储桶名称
def upload_folder_to_minio(folder_path, bucket_name):
    """
    上传整个文件夹到 MinIO，保持原始目录结构
    :param folder_path: 本地文件夹路径
    :param bucket_name: MinIO 存储桶名称
    """
    # 保存原始路径名，用于构建对象名称前缀
    rootpath = folder_path
    # 将相对路径转换为绝对路径
    folder_path = Path(folder_path).absolute()
    
    # 检查存储桶是否存在，如果不存在则创建新桶
    if not client.bucket_exists(bucket_name):
        client.make_bucket(bucket_name)
    
    # 递归遍历文件夹中的所有文件
    for root, _, files in os.walk(folder_path):
        for file in files:
            # 构建本地文件的完整路径
            local_file_path = Path(root) / file
            
            # 计算文件相对于根文件夹的路径，用于保持目录结构
            relative_path = local_file_path.relative_to(folder_path)
            
            # 构建MinIO中的对象名称，使用正斜杠作为路径分隔符
            object_name = str(rootpath)+"/"+str(relative_path).replace(os.sep, '/')
            
            try:
                # 使用fput_object上传本地文件到MinIO
                client.fput_object(bucket_name, object_name, str(local_file_path))
                print(f"上传成功: {local_file_path} -> {object_name}")
            except S3Error as exc:
                # 捕获S3Error异常并打印错误信息
                print(f"上传失败 {local_file_path}: {exc}")

# # 使用示例
# # 以下是各个函数的使用示例代码（已注释）
# bucket_name="test"
# print("1.循环遍历桶")
# list("test")

# print("2.读取文件")
# object_name = "document.txt"
# file_stream = minio_read(bucket_name, object_name)
# if file_stream:
#     content = file_stream.getvalue().decode('utf-8')
#     print(f"文件内容: {content[:100]}...")

# print("1.写入文件")
# success = minio_write("labeled", bucket_name+"/"+object_name, "Hello MinIO!")
# if success:
#     print("文件写入成功")

# 执行上传操作
# 将本地名为"pkpm"的文件夹上传到"daoluyuan"存储桶
upload_folder_to_minio(
    folder_path="pkpm",  # 本地文件夹路径
    bucket_name="labeled"  # 目标存储桶名称
)