"""pytest session 配置：统一测试数据库，所有测试类共享同一 Store 实例。"""
import os
import shutil
import tempfile

_test_dir = tempfile.mkdtemp()
WORKBENCH_TEST_DB = os.path.join(_test_dir, "workbench.sqlite3")
os.environ["WORKBENCH_DB"] = WORKBENCH_TEST_DB


def pytest_sessionfinish(session, exitstatus):
    """测试结束后清理临时数据库目录。"""
    if os.path.exists(_test_dir):
        shutil.rmtree(_test_dir, ignore_errors=True)