from minio import Minio
from minio.error import S3Error
from io import BytesIO
from pathlib import Path
import os
import argparse
import sys

# 初始化MinIO客户端连接
# 参数说明：
# - endpoint: MinIO服务器地址和端口
# - access_key: 访问密钥
# - secret_key: 密钥密码
# - secure: 是否使用HTTPS连接
def get_minio_client(endpoint="172.16.9.21:9000", 
                    access_key="admin", 
                    secret_key="admin@2025", 
                    secure=False):
    """
    创建并返回MinIO客户端实例
    
    Args:
        endpoint: MinIO服务器地址和端口
        access_key: 访问密钥
        secret_key: 密钥密码
        secure: 是否使用HTTPS连接
    
    Returns:
        Minio: MinIO客户端实例
    """
    return Minio(
        endpoint,  # MinIO服务器地址
        access_key=access_key,  # 访问密钥
        secret_key=secret_key,  # 密钥密码
        secure=secure  # 是否使用HTTPS连接
    )

# 创建默认客户端实例
client = get_minio_client()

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

def parse_arguments():
    """
    解析命令行参数
    
    Returns:
        argparse.Namespace: 解析后的参数对象
    """
    parser = argparse.ArgumentParser(description='MinIO操作工具 - 提供文件的读取、写入、列出和上传功能')
    
    # 全局参数
    parser.add_argument('--endpoint', default='172.16.9.21:9000', 
                        help='MinIO服务器地址和端口 (默认: 172.16.9.21:9000) 需要自行修改')
    parser.add_argument('--access-key', default='admin', 
                        help='MinIO访问密钥 (默认: admin) 需要自行修改')
    parser.add_argument('--secret-key', default='admin@2025', 
                        help='MinIO密钥密码 (默认: admin@2025) 需要自行修改')
    parser.add_argument('--secure', action='store_true', 
                        help='使用HTTPS连接 (默认: 使用HTTP) ')
    
    # 子命令解析器
    subparsers = parser.add_subparsers(dest='command', help='可用命令')
    
    # read命令 - 读取文件
    read_parser = subparsers.add_parser('read', help='读取MinIO中的文件')
    read_parser.add_argument('--bucket', required=True, help='存储桶名称')
    read_parser.add_argument('--object', required=True, help='文件在存储桶中的路径')
    read_parser.add_argument('--output', '-o', help='输出文件路径，默认为标准输出')
    
    # write命令 - 写入文件
    write_parser = subparsers.add_parser('write', help='写入文件到MinIO')
    write_parser.add_argument('--bucket', required=True, help='存储桶名称')
    write_parser.add_argument('--object', required=True, help='文件在存储桶中的路径')
    write_parser.add_argument('--input', '-i', help='输入文件路径，默认为标准输入')
    write_parser.add_argument('--content', help='直接提供的文件内容，与--input二选一')
    
    # list命令 - 列出存储桶内容
    list_parser = subparsers.add_parser('list', help='列出存储桶中的所有对象')
    list_parser.add_argument('--bucket', required=True, help='存储桶名称')
    
    # upload命令 - 上传文件夹
    upload_parser = subparsers.add_parser('upload', help='上传整个文件夹到MinIO')
    upload_parser.add_argument('--folder', required=True, help='本地文件夹路径')
    upload_parser.add_argument('--bucket', required=True, help='MinIO存储桶名称')
    
    return parser.parse_args()

def handle_read(args, client):
    """
    处理读取文件命令
    
    Args:
        args: 命令行参数
        client: MinIO客户端实例
    """
    file_stream = minio_read(args.bucket, args.object)
    if file_stream:
        content = file_stream.getvalue()
        if args.output:
            with open(args.output, 'wb') as f:
                f.write(content)
            print(f"文件已保存到: {args.output}")
        else:
            # 尝试作为文本输出，如果失败则输出二进制数据信息
            try:
                print(content.decode('utf-8'))
            except UnicodeDecodeError:
                print(f"[二进制文件] 大小: {len(content)} 字节")
    else:
        print(f"错误: 无法读取文件 '{args.object}'")
        sys.exit(1)

def handle_write(args, client):
    """
    处理写入文件命令
    
    Args:
        args: 命令行参数
        client: MinIO客户端实例
    """
    # 确定内容来源
    content = None
    if args.content:
        content = args.content.encode('utf-8')
    elif args.input:
        try:
            with open(args.input, 'rb') as f:
                content = f.read()
        except Exception as e:
            print(f"错误: 无法读取输入文件 '{args.input}': {e}")
            sys.exit(1)
    else:
        # 从标准输入读取
        print("从标准输入读取内容 (按Ctrl+D结束输入):")
        content = sys.stdin.buffer.read()
    
    # 写入到MinIO
    success = minio_write(args.bucket, args.object, content)
    if success:
        print(f"成功: 文件已写入到 '{args.bucket}/{args.object}'")
    else:
        print(f"错误: 无法写入文件 '{args.object}'")
        sys.exit(1)

def handle_list(args, client):
    """
    处理列出存储桶内容命令
    
    Args:
        args: 命令行参数
        client: MinIO客户端实例
    """
    list(args.bucket)

def handle_upload(args, client):
    """
    处理上传文件夹命令
    
    Args:
        args: 命令行参数
        client: MinIO客户端实例
    """
    upload_folder_to_minio(args.folder, args.bucket)

# 主函数
if __name__ == "__main__":
    # 解析命令行参数
    args = parse_arguments()
    
    # 如果没有提供命令，显示帮助信息
    if not args.command:
        print("错误: 请指定要执行的命令")
        print("使用 --help 查看可用命令")
        sys.exit(1)
    
    # 创建MinIO客户端
    client = get_minio_client(
        endpoint=args.endpoint,
        access_key=args.access_key,
        secret_key=args.secret_key,
        secure=args.secure
    )
    
    # 根据命令执行相应的操作
    if args.command == 'read':
        handle_read(args, client)
    elif args.command == 'write':
        handle_write(args, client)
    elif args.command == 'list':
        handle_list(args, client)
    elif args.command == 'upload':
        handle_upload(args, client)
    else:
        print(f"错误: 未知命令 '{args.command}'")
        sys.exit(1)