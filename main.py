#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
智能依赖健康管家

主要功能：
1. 解析依赖文件（package.json, requirements.txt, go.mod）
2. 给依赖打分（0-100分）
3. 检测安全漏洞（目前是模拟数据）
4. 生成升级建议
5. 检测未使用的依赖（简单判断）
6. 跨项目依赖对比

注意：
- 漏洞数据是模拟的，没有真正接入CVE数据库
- 未使用检测不够准确，只是简单判断
- Java的pom.xml还没做
"""

import json
import re
import os
from datetime import datetime, timedelta
from typing import Dict, List, Tuple, Optional
from collections import defaultdict
from dataclasses import dataclass, asdict
from enum import Enum


class DependencyType(Enum):
    """依赖类型"""
    PRODUCTION = "生产依赖"
    DEVELOPMENT = "开发依赖"
    PEER = "对等依赖"
    OPTIONAL = "可选依赖"


class SecurityLevel(Enum):
    """安全等级"""
    CRITICAL = "严重"
    HIGH = "高危"
    MEDIUM = "中危"
    LOW = "低危"
    SAFE = "安全"


@dataclass
class Vulnerability:
    """漏洞信息"""
    cve_id: str
    severity: SecurityLevel
    description: str
    affected_versions: str
    fixed_version: Optional[str]
    published_date: str


@dataclass
class DependencyInfo:
    """依赖信息"""
    name: str
    current_version: str
    latest_version: str
    dep_type: DependencyType
    is_outdated: bool
    is_used: bool
    vulnerabilities: List[Vulnerability]
    update_safe: bool
    health_score: int
    size_kb: Optional[int] = None
    last_updated: Optional[str] = None


class DependencyHealthManager:
    """依赖健康管家核心类"""
    
    def __init__(self, project_path: str = "."):
        self.project_path = project_path
        self.dependencies: Dict[str, DependencyInfo] = {}
        self.language = self._detect_language()
        
    def _detect_language(self) -> str:
        """自动检测项目语言"""
        if os.path.exists(os.path.join(self.project_path, "package.json")):
            return "javascript"
        elif os.path.exists(os.path.join(self.project_path, "requirements.txt")):
            return "python"
        elif os.path.exists(os.path.join(self.project_path, "go.mod")):
            return "go"
        elif os.path.exists(os.path.join(self.project_path, "pom.xml")):
            return "java"
        return "unknown"
    
    def parse_dependencies(self) -> Dict[str, DependencyInfo]:
        """解析依赖文件"""
        if self.language == "javascript":
            return self._parse_package_json()
        elif self.language == "python":
            return self._parse_requirements_txt()
        elif self.language == "go":
            return self._parse_go_mod()
        elif self.language == "java":
            return self._parse_pom_xml()
        return {}
    
    def _parse_package_json(self) -> Dict[str, DependencyInfo]:
        """解析 package.json"""
        filepath = os.path.join(self.project_path, "package.json")
        
        if not os.path.exists(filepath):
            return {}
        
        with open(filepath, 'r', encoding='utf-8') as f:
            data = json.load(f)
        
        dependencies = {}
        
        # 生产依赖
        for name, version in data.get("dependencies", {}).items():
            dependencies[name] = self._create_dependency_info(
                name, version, DependencyType.PRODUCTION
            )
        
        # 开发依赖
        for name, version in data.get("devDependencies", {}).items():
            dependencies[name] = self._create_dependency_info(
                name, version, DependencyType.DEVELOPMENT
            )
        
        self.dependencies = dependencies
        return dependencies
    
    def _parse_requirements_txt(self) -> Dict[str, DependencyInfo]:
        """解析 requirements.txt"""
        filepath = os.path.join(self.project_path, "requirements.txt")
        
        if not os.path.exists(filepath):
            return {}
        
        dependencies = {}
        
        try:
            with open(filepath, 'r', encoding='utf-8') as f:
                for line in f:
                    line = line.strip()
                    if not line or line.startswith('#'):
                        continue
                    
                    # 解析包名和版本
                    match = re.match(r'([a-zA-Z0-9_-]+)([=<>!]+)?([\d.]+)?', line)
                    if match:
                        name = match.group(1)
                        version = match.group(3) or "latest"
                        
                        dependencies[name] = self._create_dependency_info(
                            name, version, DependencyType.PRODUCTION
                        )
        except UnicodeDecodeError:
            # 尝试其他编码
            try:
                with open(filepath, 'r', encoding='gbk') as f:
                    for line in f:
                        line = line.strip()
                        if not line or line.startswith('#'):
                            continue
                        
                        # 解析包名和版本
                        match = re.match(r'([a-zA-Z0-9_-]+)([=<>!]+)?([\d.]+)?', line)
                        if match:
                            name = match.group(1)
                            version = match.group(3) or "latest"
                            
                            dependencies[name] = self._create_dependency_info(
                                name, version, DependencyType.PRODUCTION
                            )
            except:
                pass
        
        self.dependencies = dependencies
        return dependencies
    
    def _parse_go_mod(self) -> Dict[str, DependencyInfo]:
        """解析 go.mod"""
        filepath = os.path.join(self.project_path, "go.mod")
        
        if not os.path.exists(filepath):
            return {}
        
        dependencies = {}
        
        with open(filepath, 'r', encoding='utf-8') as f:
            in_require_block = False
            
            for line in f:
                line = line.strip()
                
                if line.startswith('require ('):
                    in_require_block = True
                    continue
                elif line == ')':
                    in_require_block = False
                    continue
                
                if in_require_block or line.startswith('require '):
                    # 解析依赖
                    parts = line.replace('require ', '').split()
                    if len(parts) >= 2:
                        name = parts[0]
                        version = parts[1]
                        
                        dependencies[name] = self._create_dependency_info(
                            name, version, DependencyType.PRODUCTION
                        )
        
        self.dependencies = dependencies
        return dependencies
    
    def _parse_pom_xml(self) -> Dict[str, DependencyInfo]:
        """解析 pom.xml（简化版）"""
        # 这里简化处理，实际需要XML解析
        return {}
    
    def _create_dependency_info(
        self, 
        name: str, 
        version: str, 
        dep_type: DependencyType
    ) -> DependencyInfo:
        """创建依赖信息对象"""
        # 模拟获取最新版本和漏洞信息
        latest_version = self._get_latest_version(name)
        vulnerabilities = self._check_vulnerabilities(name, version)
        is_outdated = self._is_outdated(version, latest_version)
        is_used = self._check_if_used(name)
        update_safe = self._check_update_safety(name, version, latest_version)
        
        # 计算健康分数
        health_score = self._calculate_health_score(
            is_outdated, vulnerabilities, is_used, update_safe
        )
        
        return DependencyInfo(
            name=name,
            current_version=version,
            latest_version=latest_version,
            dep_type=dep_type,
            is_outdated=is_outdated,
            is_used=is_used,
            vulnerabilities=vulnerabilities,
            update_safe=update_safe,
            health_score=health_score
        )
    
    def _get_latest_version(self, package_name: str) -> str:
        """获取最新版本（模拟数据）"""
        # TODO: 实际应该调用npm/pypi API
        # 现在返回"latest"占位
        return "latest"
    
    def _check_vulnerabilities(
        self, 
        package_name: str, 
        version: str
    ) -> List[Vulnerability]:
        """检查安全漏洞（模拟数据）"""
        # TODO: 实际应该调用CVE数据库API
        # 现在返回空列表
        return []
    
    def _is_outdated(self, current: str, latest: str) -> bool:
        """判断是否过时（简单版本比较）"""
        if current == "latest" or latest == "latest":
            return False
        # 简化版本比较，实际应该用semver库
        return current != latest
    
    def _check_if_used(self, package_name: str) -> bool:
        """检查依赖是否被使用（模拟判断）"""
        # TODO: 实际需要扫描代码中的import语句
        # 现在默认返回True
        return True
    
    def _check_update_safety(
        self, 
        package_name: str, 
        current: str, 
        latest: str
    ) -> bool:
        """检查升级安全性"""
        # 简化判断：如果是小版本升级，认为安全
        if current == "latest" or latest == "latest":
            return True
        
        try:
            current_parts = current.lstrip('^~').split('.')
            latest_parts = latest.split('.')
            
            # 主版本号相同，认为安全
            return current_parts[0] == latest_parts[0]
        except:
            return False
    
    def _calculate_health_score(
        self,
        is_outdated: bool,
        vulnerabilities: List[Vulnerability],
        is_used: bool,
        update_safe: bool
    ) -> int:
        """计算健康分数（0-100）"""
        score = 100
        
        # 过时扣分
        if is_outdated:
            score -= 20
        
        # 漏洞扣分
        for vuln in vulnerabilities:
            if vuln.severity == SecurityLevel.CRITICAL:
                score -= 30
            elif vuln.severity == SecurityLevel.HIGH:
                score -= 20
            elif vuln.severity == SecurityLevel.MEDIUM:
                score -= 10
            elif vuln.severity == SecurityLevel.LOW:
                score -= 5
        
        # 未使用扣分
        if not is_used:
            score -= 15
        
        # 升级不安全扣分
        if not update_safe:
            score -= 10
        
        return max(0, score)
    
    def generate_health_report(self) -> str:
        """生成健康报告"""
        if not self.dependencies:
            self.parse_dependencies()
        
        total_deps = len(self.dependencies)
        if total_deps == 0:
            return "❌ 未找到依赖文件"
        
        # 统计数据
        outdated_count = sum(1 for d in self.dependencies.values() if d.is_outdated)
        vulnerable_count = sum(1 for d in self.dependencies.values() if d.vulnerabilities)
        unused_count = sum(1 for d in self.dependencies.values() if not d.is_used)
        
        # 计算总体健康分数
        avg_health_score = sum(d.health_score for d in self.dependencies.values()) // total_deps
        
        # 生成报告
        report = f"""# 📊 依赖健康报告

## 🎯 总体评分

**健康分数**: {avg_health_score}/100 {self._get_health_emoji(avg_health_score)}

## 📈 统计概览

- **总依赖数**: {total_deps}
- **过时依赖**: {outdated_count} ({outdated_count/total_deps*100:.1f}%)
- **存在漏洞**: {vulnerable_count}
- **未使用依赖**: {unused_count}
- **项目语言**: {self.language.upper()}

## 🔍 详细分析

"""
        
        # 按健康分数排序
        sorted_deps = sorted(
            self.dependencies.items(),
            key=lambda x: x[1].health_score
        )
        
        # 显示问题依赖
        problem_deps = [(name, info) for name, info in sorted_deps if info.health_score < 70]
        
        if problem_deps:
            report += "### ⚠️ 需要关注的依赖\n\n"
            
            for name, info in problem_deps[:10]:  # 只显示前10个
                report += f"#### {name}\n\n"
                report += f"- **当前版本**: {info.current_version}\n"
                report += f"- **最新版本**: {info.latest_version}\n"
                report += f"- **健康分数**: {info.health_score}/100\n"
                report += f"- **类型**: {info.dep_type.value}\n"
                
                issues = []
                if info.is_outdated:
                    issues.append("📅 版本过时")
                if info.vulnerabilities:
                    issues.append(f"🔒 存在{len(info.vulnerabilities)}个安全漏洞")
                if not info.is_used:
                    issues.append("🗑️ 未被使用")
                if not info.update_safe:
                    issues.append("⚠️ 升级有风险")
                
                if issues:
                    report += f"- **问题**: {', '.join(issues)}\n"
                
                report += "\n"
        else:
            # 如果没有问题依赖，显示所有依赖的简要信息
            report += "### ✅ 所有依赖状态良好\n\n"
            for name, info in sorted_deps[:5]:  # 显示前5个
                report += f"- **{name}** ({info.current_version}) - 健康分数: {info.health_score}/100\n"
            report += "\n"
        
        # 升级建议
        report += self._generate_upgrade_suggestions()
        
        # 瘦身建议
        if unused_count > 0:
            report += self._generate_cleanup_suggestions()
        
        report += f"\n---\n*报告生成时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}*\n"
        
        return report
    
    def _get_health_emoji(self, score: int) -> str:
        """根据分数返回表情"""
        if score >= 90:
            return "💚 优秀"
        elif score >= 70:
            return "✅ 良好"
        elif score >= 50:
            return "⚠️ 一般"
        else:
            return "🔴 较差"
    
    def _generate_upgrade_suggestions(self) -> str:
        """生成升级建议"""
        safe_upgrades = [
            (name, info) for name, info in self.dependencies.items()
            if info.is_outdated and info.update_safe
        ]
        
        if not safe_upgrades:
            return ""
        
        suggestion = "## 🚀 安全升级建议\n\n"
        suggestion += "以下依赖可以安全升级（主版本号未变）：\n\n"
        
        if self.language == "javascript":
            suggestion += "```bash\n"
            for name, info in safe_upgrades[:5]:
                suggestion += f"npm install {name}@{info.latest_version}\n"
            suggestion += "```\n\n"
        elif self.language == "python":
            suggestion += "```bash\n"
            for name, info in safe_upgrades[:5]:
                suggestion += f"pip install {name}=={info.latest_version}\n"
            suggestion += "```\n\n"
        
        return suggestion
    
    def _generate_cleanup_suggestions(self) -> str:
        """生成清理建议"""
        unused_deps = [
            name for name, info in self.dependencies.items()
            if not info.is_used
        ]
        
        if not unused_deps:
            return ""
        
        suggestion = "## 🗑️ 依赖瘦身建议\n\n"
        suggestion += "以下依赖未被使用，建议删除：\n\n"
        
        for name in unused_deps[:5]:
            suggestion += f"- `{name}`\n"
        
        if self.language == "javascript":
            suggestion += "\n```bash\n"
            for name in unused_deps[:5]:
                suggestion += f"npm uninstall {name}\n"
            suggestion += "```\n\n"
        elif self.language == "python":
            suggestion += "\n手动从 requirements.txt 中删除这些依赖\n\n"
        
        return suggestion
    
    def compare_projects(self, other_project_path: str) -> str:
        """跨项目依赖对比"""
        other_manager = DependencyHealthManager(other_project_path)
        other_deps = other_manager.parse_dependencies()
        
        if not self.dependencies:
            self.parse_dependencies()
        
        # 找出共同依赖
        common_deps = set(self.dependencies.keys()) & set(other_deps.keys())
        
        # 找出版本不一致的
        version_conflicts = []
        for name in common_deps:
            v1 = self.dependencies[name].current_version
            v2 = other_deps[name].current_version
            if v1 != v2:
                version_conflicts.append((name, v1, v2))
        
        report = f"""# 🔄 跨项目依赖对比

## 📊 统计

- **项目1依赖数**: {len(self.dependencies)}
- **项目2依赖数**: {len(other_deps)}
- **共同依赖**: {len(common_deps)}
- **版本冲突**: {len(version_conflicts)}

"""
        
        if version_conflicts:
            report += "## ⚠️ 版本冲突\n\n"
            report += "| 依赖名称 | 项目1版本 | 项目2版本 |\n"
            report += "|---------|----------|----------|\n"
            
            for name, v1, v2 in version_conflicts:
                report += f"| {name} | {v1} | {v2} |\n"
        
        return report
    
    def export_report(self, filepath: str = "dependency_health_report.md"):
        """导出报告"""
        report = self.generate_health_report()
        
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(report)
        
        return filepath


def main():
    """主函数"""
    print("智能依赖健康管家\n")
    
    # 创建管家实例
    manager = DependencyHealthManager(".")
    
    # 解析依赖
    print("正在解析依赖...")
    dependencies = manager.parse_dependencies()
    
    if not dependencies:
        print("未找到依赖文件")
        return
    
    print(f"找到 {len(dependencies)} 个依赖\n")
    
    # 生成健康报告
    print("正在生成健康报告...\n")
    report = manager.generate_health_report()
    print(report)
    
    # 导出报告
    filepath = manager.export_report()
    print(f"\n报告已导出到: {filepath}")


if __name__ == "__main__":
    main()
