#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
智能依赖健康管家 - 单元测试
确保所有功能正常工作
"""

import unittest
import sys
import os
import json
import tempfile
import shutil
from datetime import datetime

# 添加父目录到路径
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from main import (
    DependencyHealthManager,
    DependencyType,
    SecurityLevel,
    Vulnerability,
    DependencyInfo
)


class TestDependencyHealthManager(unittest.TestCase):
    """测试依赖健康管家"""
    
    def setUp(self):
        """每个测试前的准备工作"""
        # 创建临时目录
        self.test_dir = tempfile.mkdtemp()
        self.manager = DependencyHealthManager(self.test_dir)
    
    def tearDown(self):
        """每个测试后的清理工作"""
        # 删除临时目录
        if os.path.exists(self.test_dir):
            shutil.rmtree(self.test_dir)
    
    def test_detect_language_javascript(self):
        """测试检测JavaScript项目"""
        # 创建package.json
        package_json = {
            "name": "test-project",
            "version": "1.0.0",
            "dependencies": {}
        }
        
        with open(os.path.join(self.test_dir, "package.json"), 'w') as f:
            json.dump(package_json, f)
        
        manager = DependencyHealthManager(self.test_dir)
        self.assertEqual(manager.language, "javascript")
    
    def test_detect_language_python(self):
        """测试检测Python项目"""
        # 创建requirements.txt
        with open(os.path.join(self.test_dir, "requirements.txt"), 'w') as f:
            f.write("requests==2.28.0\n")
        
        manager = DependencyHealthManager(self.test_dir)
        self.assertEqual(manager.language, "python")
    
    def test_detect_language_go(self):
        """测试检测Go项目"""
        # 创建go.mod
        with open(os.path.join(self.test_dir, "go.mod"), 'w') as f:
            f.write("module test\n\ngo 1.19\n")
        
        manager = DependencyHealthManager(self.test_dir)
        self.assertEqual(manager.language, "go")
    
    def test_detect_language_unknown(self):
        """测试检测未知项目"""
        manager = DependencyHealthManager(self.test_dir)
        self.assertEqual(manager.language, "unknown")
    
    def test_parse_package_json_dependencies(self):
        """测试解析package.json的生产依赖"""
        package_json = {
            "name": "test-project",
            "version": "1.0.0",
            "dependencies": {
                "express": "^4.18.0",
                "lodash": "^4.17.21"
            }
        }
        
        with open(os.path.join(self.test_dir, "package.json"), 'w') as f:
            json.dump(package_json, f)
        
        manager = DependencyHealthManager(self.test_dir)
        deps = manager.parse_dependencies()
        
        self.assertEqual(len(deps), 2)
        self.assertIn("express", deps)
        self.assertIn("lodash", deps)
        self.assertEqual(deps["express"].current_version, "^4.18.0")
        self.assertEqual(deps["express"].dep_type, DependencyType.PRODUCTION)
    
    def test_parse_package_json_dev_dependencies(self):
        """测试解析package.json的开发依赖"""
        package_json = {
            "name": "test-project",
            "version": "1.0.0",
            "devDependencies": {
                "jest": "^29.0.0",
                "eslint": "^8.0.0"
            }
        }
        
        with open(os.path.join(self.test_dir, "package.json"), 'w') as f:
            json.dump(package_json, f)
        
        manager = DependencyHealthManager(self.test_dir)
        deps = manager.parse_dependencies()
        
        self.assertEqual(len(deps), 2)
        self.assertIn("jest", deps)
        self.assertEqual(deps["jest"].dep_type, DependencyType.DEVELOPMENT)
    
    def test_parse_package_json_mixed_dependencies(self):
        """测试解析package.json的混合依赖"""
        package_json = {
            "name": "test-project",
            "version": "1.0.0",
            "dependencies": {
                "express": "^4.18.0"
            },
            "devDependencies": {
                "jest": "^29.0.0"
            }
        }
        
        with open(os.path.join(self.test_dir, "package.json"), 'w') as f:
            json.dump(package_json, f)
        
        manager = DependencyHealthManager(self.test_dir)
        deps = manager.parse_dependencies()
        
        self.assertEqual(len(deps), 2)
        self.assertEqual(deps["express"].dep_type, DependencyType.PRODUCTION)
        self.assertEqual(deps["jest"].dep_type, DependencyType.DEVELOPMENT)
    
    def test_parse_requirements_txt(self):
        """测试解析requirements.txt"""
        requirements = """requests==2.28.0
flask>=2.0.0
django==4.1.0
# 这是注释
pytest==7.2.0
"""
        
        with open(os.path.join(self.test_dir, "requirements.txt"), 'w') as f:
            f.write(requirements)
        
        manager = DependencyHealthManager(self.test_dir)
        deps = manager.parse_dependencies()
        
        self.assertEqual(len(deps), 4)
        self.assertIn("requests", deps)
        self.assertIn("flask", deps)
        self.assertIn("django", deps)
        self.assertIn("pytest", deps)
        self.assertEqual(deps["requests"].current_version, "2.28.0")
    
    def test_parse_requirements_txt_with_operators(self):
        """测试解析带运算符的requirements.txt"""
        requirements = """requests>=2.28.0
flask<3.0.0
django~=4.1.0
"""
        
        with open(os.path.join(self.test_dir, "requirements.txt"), 'w') as f:
            f.write(requirements)
        
        manager = DependencyHealthManager(self.test_dir)
        deps = manager.parse_dependencies()
        
        self.assertEqual(len(deps), 3)
        self.assertIn("requests", deps)
        self.assertIn("flask", deps)
        self.assertIn("django", deps)
    
    def test_parse_go_mod(self):
        """测试解析go.mod"""
        go_mod = """module example.com/myproject

go 1.19

require (
    github.com/gin-gonic/gin v1.9.0
    github.com/stretchr/testify v1.8.1
)

require github.com/gorilla/mux v1.8.0
"""
        
        with open(os.path.join(self.test_dir, "go.mod"), 'w') as f:
            f.write(go_mod)
        
        manager = DependencyHealthManager(self.test_dir)
        deps = manager.parse_dependencies()
        
        self.assertGreaterEqual(len(deps), 2)
        self.assertIn("github.com/gin-gonic/gin", deps)
        self.assertIn("github.com/stretchr/testify", deps)
    
    def test_parse_empty_file(self):
        """测试解析空文件"""
        with open(os.path.join(self.test_dir, "package.json"), 'w') as f:
            json.dump({"name": "test", "version": "1.0.0"}, f)
        
        manager = DependencyHealthManager(self.test_dir)
        deps = manager.parse_dependencies()
        
        self.assertEqual(len(deps), 0)
    
    def test_dependency_info_creation(self):
        """测试依赖信息对象创建"""
        dep_info = self.manager._create_dependency_info(
            "express",
            "^4.18.0",
            DependencyType.PRODUCTION
        )
        
        self.assertEqual(dep_info.name, "express")
        self.assertEqual(dep_info.current_version, "^4.18.0")
        self.assertEqual(dep_info.dep_type, DependencyType.PRODUCTION)
        self.assertIsInstance(dep_info.health_score, int)
        self.assertGreaterEqual(dep_info.health_score, 0)
        self.assertLessEqual(dep_info.health_score, 100)
    
    def test_health_score_calculation(self):
        """测试健康分数计算"""
        # 完全健康的依赖
        score1 = self.manager._calculate_health_score(
            is_outdated=False,
            vulnerabilities=[],
            is_used=True,
            update_safe=True
        )
        self.assertEqual(score1, 100)
        
        # 过时的依赖
        score2 = self.manager._calculate_health_score(
            is_outdated=True,
            vulnerabilities=[],
            is_used=True,
            update_safe=True
        )
        self.assertEqual(score2, 80)
        
        # 有漏洞的依赖
        vuln = Vulnerability(
            cve_id="CVE-2023-1234",
            severity=SecurityLevel.HIGH,
            description="Test vulnerability",
            affected_versions="<4.0.0",
            fixed_version="4.0.0",
            published_date="2023-01-01"
        )
        score3 = self.manager._calculate_health_score(
            is_outdated=False,
            vulnerabilities=[vuln],
            is_used=True,
            update_safe=True
        )
        self.assertEqual(score3, 80)
        
        # 未使用的依赖
        score4 = self.manager._calculate_health_score(
            is_outdated=False,
            vulnerabilities=[],
            is_used=False,
            update_safe=True
        )
        self.assertEqual(score4, 85)
    
    def test_health_score_minimum(self):
        """测试健康分数最小值"""
        # 所有问题都有
        critical_vuln = Vulnerability(
            cve_id="CVE-2023-9999",
            severity=SecurityLevel.CRITICAL,
            description="Critical vulnerability",
            affected_versions="*",
            fixed_version=None,
            published_date="2023-01-01"
        )
        
        score = self.manager._calculate_health_score(
            is_outdated=True,
            vulnerabilities=[critical_vuln],
            is_used=False,
            update_safe=False
        )
        
        self.assertGreaterEqual(score, 0)
        self.assertLessEqual(score, 100)
    
    def test_generate_health_report_no_dependencies(self):
        """测试生成空项目的健康报告"""
        report = self.manager.generate_health_report()
        
        self.assertIn("未找到依赖文件", report)
    
    def test_generate_health_report_with_dependencies(self):
        """测试生成有依赖的健康报告"""
        package_json = {
            "name": "test-project",
            "version": "1.0.0",
            "dependencies": {
                "express": "^4.18.0",
                "lodash": "^4.17.21"
            }
        }
        
        with open(os.path.join(self.test_dir, "package.json"), 'w') as f:
            json.dump(package_json, f)
        
        manager = DependencyHealthManager(self.test_dir)
        report = manager.generate_health_report()
        
        self.assertIn("依赖健康报告", report)
        self.assertIn("健康分数", report)
        self.assertIn("总依赖数", report)
        self.assertIn("express", report)
        self.assertIn("lodash", report)
    
    def test_report_contains_statistics(self):
        """测试报告包含统计信息"""
        package_json = {
            "name": "test-project",
            "version": "1.0.0",
            "dependencies": {
                "express": "^4.18.0"
            }
        }
        
        with open(os.path.join(self.test_dir, "package.json"), 'w') as f:
            json.dump(package_json, f)
        
        manager = DependencyHealthManager(self.test_dir)
        report = manager.generate_health_report()
        
        self.assertIn("总依赖数", report)
        self.assertIn("过时依赖", report)
        self.assertIn("存在漏洞", report)
        self.assertIn("未使用依赖", report)
    
    def test_export_report(self):
        """测试导出报告"""
        package_json = {
            "name": "test-project",
            "version": "1.0.0",
            "dependencies": {
                "express": "^4.18.0"
            }
        }
        
        with open(os.path.join(self.test_dir, "package.json"), 'w') as f:
            json.dump(package_json, f)
        
        manager = DependencyHealthManager(self.test_dir)
        filepath = os.path.join(self.test_dir, "test_report.md")
        result = manager.export_report(filepath)
        
        self.assertEqual(result, filepath)
        self.assertTrue(os.path.exists(filepath))
        
        # 验证文件内容
        with open(filepath, 'r', encoding='utf-8') as f:
            content = f.read()
            self.assertIn("依赖健康报告", content)
    
    def test_compare_projects(self):
        """测试跨项目对比"""
        # 创建第一个项目
        package_json1 = {
            "name": "project1",
            "version": "1.0.0",
            "dependencies": {
                "express": "^4.18.0",
                "lodash": "^4.17.21"
            }
        }
        
        with open(os.path.join(self.test_dir, "package.json"), 'w') as f:
            json.dump(package_json1, f)
        
        # 创建第二个项目
        test_dir2 = tempfile.mkdtemp()
        package_json2 = {
            "name": "project2",
            "version": "1.0.0",
            "dependencies": {
                "express": "^4.17.0",  # 不同版本
                "axios": "^1.0.0"
            }
        }
        
        with open(os.path.join(test_dir2, "package.json"), 'w') as f:
            json.dump(package_json2, f)
        
        try:
            manager = DependencyHealthManager(self.test_dir)
            report = manager.compare_projects(test_dir2)
            
            self.assertIn("跨项目依赖对比", report)
            self.assertIn("共同依赖", report)
            self.assertIn("版本冲突", report)
            self.assertIn("express", report)
        finally:
            shutil.rmtree(test_dir2)
    
    def test_get_health_emoji(self):
        """测试健康表情符号"""
        self.assertIn("优秀", self.manager._get_health_emoji(95))
        self.assertIn("良好", self.manager._get_health_emoji(75))
        self.assertIn("一般", self.manager._get_health_emoji(55))
        self.assertIn("较差", self.manager._get_health_emoji(35))
    
    def test_check_update_safety(self):
        """测试升级安全性检查"""
        # 小版本升级 - 安全
        safe1 = self.manager._check_update_safety("express", "4.17.0", "4.18.0")
        self.assertTrue(safe1)
        
        # 主版本升级 - 不安全
        safe2 = self.manager._check_update_safety("express", "4.18.0", "5.0.0")
        self.assertFalse(safe2)
        
        # 相同版本 - 安全
        safe3 = self.manager._check_update_safety("express", "4.18.0", "4.18.0")
        self.assertTrue(safe3)
    
    def test_is_outdated(self):
        """测试过时检测"""
        self.assertTrue(self.manager._is_outdated("1.0.0", "2.0.0"))
        self.assertFalse(self.manager._is_outdated("2.0.0", "2.0.0"))
        self.assertFalse(self.manager._is_outdated("latest", "2.0.0"))
        self.assertFalse(self.manager._is_outdated("1.0.0", "latest"))


class TestDependencyType(unittest.TestCase):
    """测试依赖类型枚举"""
    
    def test_dependency_types(self):
        """测试依赖类型常量"""
        self.assertEqual(DependencyType.PRODUCTION.value, "生产依赖")
        self.assertEqual(DependencyType.DEVELOPMENT.value, "开发依赖")
        self.assertEqual(DependencyType.PEER.value, "对等依赖")
        self.assertEqual(DependencyType.OPTIONAL.value, "可选依赖")


class TestSecurityLevel(unittest.TestCase):
    """测试安全等级枚举"""
    
    def test_security_levels(self):
        """测试安全等级常量"""
        self.assertEqual(SecurityLevel.CRITICAL.value, "严重")
        self.assertEqual(SecurityLevel.HIGH.value, "高危")
        self.assertEqual(SecurityLevel.MEDIUM.value, "中危")
        self.assertEqual(SecurityLevel.LOW.value, "低危")
        self.assertEqual(SecurityLevel.SAFE.value, "安全")


class TestVulnerability(unittest.TestCase):
    """测试漏洞信息类"""
    
    def test_vulnerability_creation(self):
        """测试创建漏洞对象"""
        vuln = Vulnerability(
            cve_id="CVE-2023-1234",
            severity=SecurityLevel.HIGH,
            description="Test vulnerability",
            affected_versions="<4.0.0",
            fixed_version="4.0.0",
            published_date="2023-01-01"
        )
        
        self.assertEqual(vuln.cve_id, "CVE-2023-1234")
        self.assertEqual(vuln.severity, SecurityLevel.HIGH)
        self.assertEqual(vuln.description, "Test vulnerability")
        self.assertEqual(vuln.affected_versions, "<4.0.0")
        self.assertEqual(vuln.fixed_version, "4.0.0")
        self.assertEqual(vuln.published_date, "2023-01-01")


class TestDependencyInfo(unittest.TestCase):
    """测试依赖信息类"""
    
    def test_dependency_info_creation(self):
        """测试创建依赖信息对象"""
        dep_info = DependencyInfo(
            name="express",
            current_version="4.18.0",
            latest_version="4.18.2",
            dep_type=DependencyType.PRODUCTION,
            is_outdated=True,
            is_used=True,
            vulnerabilities=[],
            update_safe=True,
            health_score=80
        )
        
        self.assertEqual(dep_info.name, "express")
        self.assertEqual(dep_info.current_version, "4.18.0")
        self.assertEqual(dep_info.latest_version, "4.18.2")
        self.assertEqual(dep_info.dep_type, DependencyType.PRODUCTION)
        self.assertTrue(dep_info.is_outdated)
        self.assertTrue(dep_info.is_used)
        self.assertEqual(len(dep_info.vulnerabilities), 0)
        self.assertTrue(dep_info.update_safe)
        self.assertEqual(dep_info.health_score, 80)


def run_tests():
    """运行所有测试"""
    # 创建测试套件
    loader = unittest.TestLoader()
    suite = unittest.TestSuite()
    
    # 添加测试
    suite.addTests(loader.loadTestsFromTestCase(TestDependencyHealthManager))
    suite.addTests(loader.loadTestsFromTestCase(TestDependencyType))
    suite.addTests(loader.loadTestsFromTestCase(TestSecurityLevel))
    suite.addTests(loader.loadTestsFromTestCase(TestVulnerability))
    suite.addTests(loader.loadTestsFromTestCase(TestDependencyInfo))
    
    # 运行测试
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(suite)
    
    # 返回结果
    return result.wasSuccessful()


if __name__ == "__main__":
    print("=" * 70)
    print("智能依赖健康管家 - 单元测试")
    print("=" * 70)
    print()
    
    success = run_tests()
    
    print()
    print("=" * 70)
    if success:
        print("✅ 所有测试通过！")
    else:
        print("❌ 部分测试失败！")
    print("=" * 70)
    
    sys.exit(0 if success else 1)
