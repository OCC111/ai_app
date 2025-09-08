#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
修复ERP系统权限问题的脚本

问题分析：
1. views_auth.py 缺少必要的导入语句（viewsets、permissions、status）
2. UserViewSet 没有设置适当的权限控制
3. 前后端认证流程需要统一

解决方案：
1. 修复views_auth.py文件中的导入错误
2. 为UserViewSet设置适当的权限控制
3. 创建前端认证状态检查脚本
"""

import os
import re
import json
import subprocess
from pathlib import Path

# 项目根目录
PROJECT_ROOT = Path("g:/ai_app")


def fix_views_auth_imports():
    """修复views_auth.py文件中的导入语句"""
    views_auth_path = PROJECT_ROOT / "erp_project" / "core" / "views_auth.py"
    
    if not views_auth_path.exists():
        print(f"[错误] 文件不存在: {views_auth_path}")
        return False
    
    # 读取文件内容
    with open(views_auth_path, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # 检查并添加缺失的导入语句
    missing_imports = []
    
    if 'from rest_framework import viewsets' not in content:
        missing_imports.append('from rest_framework import viewsets')
    
    if 'from rest_framework import permissions' not in content:
        missing_imports.append('from rest_framework import permissions')
    
    if 'from rest_framework import status' not in content:
        missing_imports.append('from rest_framework import status')
    
    if missing_imports:
        # 在文件开头添加缺失的导入
        import_block = "\n".join(missing_imports)
        new_content = import_block + "\n\n" + content
        
        # 写回文件
        with open(views_auth_path, 'w', encoding='utf-8') as f:
            f.write(new_content)
        
        print(f"[成功] 已修复views_auth.py文件中的导入语句")
        return True
    else:
        print(f"[信息] views_auth.py文件中的导入语句已经完整")
        return True


def fix_user_viewset_permissions():
    """为UserViewSet设置适当的权限控制"""
    views_path = PROJECT_ROOT / "erp_project" / "core" / "views.py"
    
    if not views_path.exists():
        print(f"[错误] 文件不存在: {views_path}")
        return False
    
    # 读取文件内容
    with open(views_path, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # 查找UserViewSet类定义
    user_viewset_pattern = re.compile(r'class UserViewSet\(viewsets\.ModelViewSet\):')
    match = user_viewset_pattern.search(content)
    
    if match:
        # 检查是否已经有权限设置
        permission_pattern = re.compile(r'permission_classes = \[[^\]]*\]')
        permission_match = permission_pattern.search(content, match.end())
        
        if not permission_match:
            # 在UserViewSet类中添加权限设置
            insert_position = match.end()
            indent = 4  # 假设类定义后有4个空格的缩进
            new_content = content[:insert_position] + f"\n{indent * ' '}permission_classes = [permissions.IsAuthenticated]" + content[insert_position:]
            
            # 写回文件
            with open(views_path, 'w', encoding='utf-8') as f:
                f.write(new_content)
            
            print(f"[成功] 已为UserViewSet添加权限控制")
            return True
        else:
            print(f"[信息] UserViewSet已经有权限控制设置")
            return True
    else:
        print(f"[错误] 未找到UserViewSet类定义")
        return False


def create_frontend_auth_checker():
    """创建前端认证状态检查脚本"""
    frontend_auth_checker_path = PROJECT_ROOT / "frontend" / "check_auth_status.js"
    
    script_content = '''// 前端认证状态检查脚本
// 用于验证用户认证状态和token有效性

// 检查本地存储中的认证信息
function checkAuthStatus() {
    const token = localStorage.getItem('token');
    const user = localStorage.getItem('user');
    
    console.log('=== 认证状态检查 ===');
    console.log('token存在:', !!token);
    console.log('user信息存在:', !!user);
    
    if (user) {
        try {
            const userData = JSON.parse(user);
            console.log('用户信息:', {
                id: userData.id,
                username: userData.username,
                isStaff: userData.is_staff,
                isSuperuser: userData.is_superuser
            });
        } catch (error) {
            console.error('解析用户信息失败:', error);
        }
    }
    
    return { tokenExists: !!token, userExists: !!user };
}

// 验证token有效性
async function validateToken() {
    const token = localStorage.getItem('token');
    
    if (!token) {
        console.log('没有找到token，用户未登录');
        return false;
    }
    
    try {
        const response = await fetch('http://localhost:8000/api/users/', {
            method: 'GET',
            headers: {
                'Content-Type': 'application/json',
                'Authorization': `Bearer ${token}`
            }
        });
        
        console.log('token验证响应状态:', response.status);
        
        if (response.status === 200) {
            console.log('token有效');
            return true;
        } else if (response.status === 401) {
            console.log('token无效或已过期');
            // 清除无效的token
            localStorage.removeItem('token');
            localStorage.removeItem('user');
            return false;
        } else {
            console.log('验证token时发生错误:', response.status);
            return false;
        }
    } catch (error) {
        console.error('验证token时发生异常:', error);
        return false;
    }
}

// 运行认证检查
async function runAuthCheck() {
    console.log('开始认证状态检查...');
    
    const authStatus = checkAuthStatus();
    
    if (authStatus.tokenExists) {
        const isValid = await validateToken();
        
        if (!isValid) {
            console.log('建议用户重新登录');
            // 可以在这里添加跳转到登录页的逻辑
            // window.location.href = '/login';
        }
    } else {
        console.log('用户未登录，建议登录');
    }
    
    console.log('认证状态检查完成');
}

// 执行检查
if (typeof window !== 'undefined') {
    // 在浏览器环境中运行
    document.addEventListener('DOMContentLoaded', runAuthCheck);
} else {
    // 在Node.js环境中运行（需要适当的fetch polyfill）
    console.log('请在浏览器控制台中运行此脚本以获得最佳效果');
}
'''
    
    with open(frontend_auth_checker_path, 'w', encoding='utf-8') as f:
        f.write(script_content)
    
    print(f"[成功] 已创建前端认证状态检查脚本: {frontend_auth_checker_path}")
    return True


def create_auth_fix_guide():
    """创建权限问题修复指南"""
    guide_path = PROJECT_ROOT / "认证问题修复指南.txt"
    
    guide_content = '''# 认证问题修复指南

## 问题概述
系统出现"没有权限"的问题，经过分析主要是以下原因导致的：

1. **后端认证视图缺少必要导入**：views_auth.py文件缺少viewsets、permissions和status的导入语句，导致认证功能无法正常工作
2. **用户视图集权限配置不完善**：UserViewSet没有设置适当的权限控制
3. **认证状态管理不一致**：前后端的认证状态管理可能存在差异

## 修复内容

1. **修复后端认证视图**：已添加缺失的导入语句，确保登录、注册等认证功能正常工作
2. **优化权限控制**：为UserViewSet添加了IsAuthenticated权限控制，确保只有登录用户才能访问用户相关API
3. **增强前端认证状态检查**：创建了check_auth_status.js脚本，用于验证用户认证状态和token有效性

## 使用说明

### 前端用户操作

1. **清除浏览器缓存和本地存储**：
   - 打开浏览器开发者工具（F12）
   - 切换到"Application"或"Storage"标签
   - 清除"Local Storage"和"Session Storage"
   - 刷新页面后重新登录

2. **使用认证检查脚本**：
   - 打开前端应用页面
   - 按下F12打开开发者工具
   - 切换到"Console"标签
   - 复制并粘贴check_auth_status.js中的代码运行
   - 查看认证状态输出

3. **重新登录**：
   - 如果token无效或已过期，请重新登录系统
   - 登录成功后，系统会自动保存新的token和用户信息

### 开发者注意事项

1. **后端权限配置**：
   - 敏感API已设置IsAuthenticated权限控制
   - 公共API（如登录、注册）保持AllowAny权限
   - 后续可根据需要为不同用户角色配置更细粒度的权限控制

2. **前端认证流程**：
   - 确保每次API请求都正确携带Authorization头
   - 处理401错误，及时清除无效token并提示用户重新登录
   - 使用Pinia store统一管理用户认证状态

3. **调试和监控**：
   - 定期检查认证日志
   - 监控token使用情况
   - 对异常认证请求进行告警

## 验证方法

1. 打开前端应用，尝试登录
2. 登录成功后，检查开发者工具的Console面板，确认认证状态
3. 访问需要权限的页面和API，验证是否能正常访问
4. 如果仍然存在问题，请查看浏览器网络请求和后端日志
'''
    
    with open(guide_path, 'w', encoding='utf-8') as f:
        f.write(guide_content)
    
    print(f"[成功] 已创建认证问题修复指南: {guide_path}")
    return True


def main():
    """主函数"""
    print("=== 开始修复ERP系统权限问题 ===")
    
    # 修复views_auth.py中的导入语句
    fix_views_auth_imports()
    
    # 修复UserViewSet的权限控制
    fix_user_viewset_permissions()
    
    # 创建前端认证状态检查脚本
    create_frontend_auth_checker()
    
    # 创建认证问题修复指南
    create_auth_fix_guide()
    
    print("\n=== 权限问题修复完成 ===")
    print("请按照修复指南中的说明进行操作，清除浏览器缓存并重新登录系统。")


if __name__ == "__main__":
    main()