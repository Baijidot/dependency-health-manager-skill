#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
智能依赖健康管家 - 完整使用示例
演示所有核心功能的实际应用
"""

import sys
import os
import json
import tempfile
import shutil

# 添加父目录到路径
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from main import DependencyHealthManager


def demo_javascript_project():
    """示例1: JavaScript项目健康检查"""
    print("=" * 70)
    print("示例1: JavaScript项目健康检查")
    print("=" * 70)
    
    # 创建临时项目
    temp_dir = tempfile.mkdtemp()
    
    try:
        # 创建package.json
        package_json = {
            "name": "demo-project",
            "version": "1.0.0",
            "dependencies": {
                "express": "^4.18.0",
                "lodash": "^4.17.21",
                "axios": "^1.4.0",
                "react": "^18.2.0"
            },
            "devDependencies": {
                "jest": "^29.0.0",
                "eslint": "^8.0.0"
            }
        }
        
        with open(os.path.join(temp_dir, "package.json"), 'w') as f:
            json.dump(package_json, f, indent=2)
        
        # 创建管家实例
        manager = DependencyHealthManager(temp_dir)
        
        # 解析依赖
        print("\n📦 正在解析依赖...")
        dependencies = manager.parse_dependencies()
        print(f"✅ 找到 {len(dependencies)} 个依赖")
        
        # 生成健康报告
        print("\n📊 正在生成健康报告...\n")
        report = manager.generate_health_report()
        print(report)
        
        # 导出报告
        report_path = os.path.join(temp_dir, "health_report.md")
        manager.export_report(report_path)
        print(f"\n💾 报告已导出到: {report_path}")
        
    finally:
        # 清理临时目录
        shutil.rmtree(temp_dir)


def demo_python_project():
    """示例2: Python项目健康检查"""
    print("\n" + "=" * 70)
    print("示例2: Python项目健康检查")
    print("=" * 70)
    
    # 创建临时项目
    temp_dir = tempfile.mkdtemp()
    
    try:
        # 创建requirements.txt
        requirements = """requests==2.28.0
flask==2.3.0
django==4.2.0
pytest==7.4.0
numpy==1.24.0
pandas==2.0.0
"""
        
        with open(os.path.join(temp_dir, "requirements.txt"), 'w') as f:
            f.write(requirements)
        
        # 创建管家实例
        manager = DependencyHealthManager(temp_dir)
        
        # 解析依赖
        print("\n📦 正在解析依赖...")
        dependencies = manager.parse_dependencies()
        print(f"✅ 找到 {len(dependencies)} 个依赖")
        
        # 显示每个依赖的健康分数
        print("\n📊 依赖健康分数:")
        for name, info in dependencies.items():
            emoji = "💚" if info.health_score >= 80 else "⚠️" if info.health_score >= 60 else "🔴"
            print(f"  {emoji} {name:15s} - {info.health_score}/100")
        
        # 生成报告
        report = manager.generate_health_report()
        print(f"\n{report}")
        
    finally:
        # 清理临时目录
        shutil.rmtree(temp_dir)


def demo_go_project():
    """示例3: Go项目健康检查"""
    print("\n" + "=" * 70)
    print("示例3: Go项目健康检查")
    print("=" * 70)
    
    # 创建临时项目
    temp_dir = tempfile.mkdtemp()
    
    try:
        # 创建go.mod
        go_mod = """module example.com/myproject

go 1.19

require (
    github.com/gin-gonic/gin v1.9.0
    github.com/stretchr/testify v1.8.1
    github.com/gorilla/mux v1.8.0
)
"""
        
        with open(os.path.join(temp_dir, "go.mod"), 'w') as f:
            f.write(go_mod)
        
        # 创建管家实例
        manager = DependencyHealthManager(temp_dir)
        
        # 解析依赖
        print("\n📦 正在解析依赖...")
        dependencies = manager.parse_dependencies()
        print(f"✅ 找到 {len(dependencies)} 个依赖")
        
        # 生成报告
        report = manager.generate_health_report()
        print(f"\n{report}")
        
    finally:
        # 清理临时目录
        shutil.rmtree(temp_dir)


def demo_cross_project_comparison():
    """示例4: 跨项目依赖对比"""
    print("\n" + "=" * 70)
    print("示例4: 跨项目依赖对比")
    print("=" * 70)
    
    # 创建两个临时项目
    temp_dir1 = tempfile.mkdtemp()
    temp_dir2 = tempfile.mkdtemp()
    
    try:
        # 项目1
        package_json1 = {
            "name": "project-a",
            "version": "1.0.0",
            "dependencies": {
                "express": "^4.18.0",
                "lodash": "^4.17.21",
                "axios": "^1.4.0"
            }
        }
        
        with open(os.path.join(temp_dir1, "package.json"), 'w') as f:
            json.dump(package_json1, f)
        
        # 项目2
        package_json2 = {
            "name": "project-b",
            "version": "1.0.0",
            "dependencies": {
                "express": "^4.17.0",  # 不同版本
                "lodash": "^4.17.21",  # 相同版本
                "react": "^18.2.0"     # 项目1没有
            }
        }
        
        with open(os.path.join(temp_dir2, "package.json"), 'w') as f:
            json.dump(package_json2, f)
        
        # 创建管家实例
        manager1 = DependencyHealthManager(temp_dir1)
        
        # 对比两个项目
        print("\n🔄 正在对比两个项目...")
        comparison_report = manager1.compare_projects(temp_dir2)
        print(comparison_report)
        
    finally:
        # 清理临时目录
        shutil.rmtree(temp_dir1)
        shutil.rmtree(temp_dir2)


def demo_batch_check():
    """示例5: 批量检查多个项目"""
    print("\n" + "=" * 70)
    print("示例5: 批量检查多个项目")
    print("=" * 70)
    
    # 创建多个临时项目
    projects = []
    
    try:
        for i in range(3):
            temp_dir = tempfile.mkdtemp()
            projects.append(temp_dir)
            
            # 创建package.json
            package_json = {
                "name": f"project-{i+1}",
                "version": "1.0.0",
                "dependencies": {
                    "express": f"^4.{17+i}.0",
                    "lodash": "^4.17.21"
                }
            }
            
            with open(os.path.join(temp_dir, "package.json"), 'w') as f:
                json.dump(package_json, f)
        
        # 批量检查
        print(f"\n📦 正在检查 {len(projects)} 个项目...\n")
        
        for i, project_path in enumerate(projects, 1):
            print(f"项目 {i}:")
            manager = DependencyHealthManager(project_path)
            dependencies = manager.parse_dependencies()
            
            # 计算平均健康分数
            if dependencies:
                avg_score = sum(d.health_score for d in dependencies.values()) // len(dependencies)
                emoji = "💚" if avg_score >= 80 else "⚠️" if avg_score >= 60 else "🔴"
                print(f"  {emoji} 依赖数: {len(dependencies)}, 平均健康分数: {avg_score}/100")
            else:
                print(f"  ❌ 未找到依赖")
            print()
        
    finally:
        # 清理临时目录
        for project_path in projects:
            shutil.rmtree(project_path)


def main():
    """运行所有示例"""
    print("\n")
    print("╔" + "=" * 68 + "╗")
    print("║" + " " * 15 + "智能依赖健康管家 - 完整示例" + " " * 15 + "║")
    print("╚" + "=" * 68 + "╝")
    
    demos = [
        demo_javascript_project,
        demo_python_project,
        demo_go_project,
        demo_cross_project_comparison,
        demo_batch_check,
    ]
    
    for demo in demos:
        try:
            demo()
        except Exception as e:
            print(f"\n❌ 示例运行出错: {e}")
        print("\n")
    
    print("=" * 70)
    print("✅ 所有示例运行完成！")
    print("=" * 70)


if __name__ == "__main__":
    main()
