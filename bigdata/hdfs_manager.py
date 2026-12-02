from .runner import run
def value(config, key): return config.get(key) if hasattr(config, "get") else getattr(config, key)
def create_directory(config): return run([value(config, "HADOOP_BIN"), "fs", "-mkdir", "-p", value(config, "HDFS_BASE")])
def list_files(config): return run([value(config, "HADOOP_BIN"), "fs", "-ls", value(config, "HDFS_BASE")])
def inspect(config, path): return run([value(config, "HADOOP_BIN"), "fs", "-cat", path])
