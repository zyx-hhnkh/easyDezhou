#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
调试日志模块 - 用于集中输出调试信息
"""

import os
import sys
from datetime import datetime
from contextlib import contextmanager

class DebugLogger:
    def __init__(self, log_file="debug.log"):
        self.log_file = log_file
        self.log_buffer = []
        # 日志级别控制
        self.log_levels = {
            "DEBUG": 0,
            "INFO": 1, 
            "WARNING": 2,
            "ERROR": 3
        }
        self.current_level = 1  # 默认显示INFO及以上级别
        # 控制终端输出
        self.console_output = False  # 默认关闭终端输出
        # 隐藏特定类型的日志
        self.hidden_patterns = [
            "创建卡牌",
            "创建手牌", 
            "初始化牌堆",
            "评估5张牌",
            "评估最佳牌力",
            "玩家排名"
        ]
        
    def should_log(self, message, level="INFO"):
        """判断是否应该输出日志"""
        # 检查日志级别
        if self.log_levels.get(level, 0) < self.current_level:
            return False
        
        # 检查是否包含隐藏模式
        for pattern in self.hidden_patterns:
            if pattern in message:
                return False
                
        return True
        
    def log(self, message, level="INFO"):
        """记录日志"""
        if not self.should_log(message, level):
            return
            
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        log_entry = f"[{timestamp}] [{level}] {message}"
        self.log_buffer.append(log_entry)
        
        # 根据设置决定是否输出到控制台
        if self.console_output:
            print(log_entry)
        
    def info(self, message):
        """信息级别日志"""
        self.log(message, "INFO")
        
    def error(self, message):
        """错误级别日志"""
        self.log(message, "ERROR")
        
    def warning(self, message):
        """警告级别日志"""
        self.log(message, "WARNING")
        
    def debug(self, message):
        """调试级别日志"""
        self.log(message, "DEBUG")
        
    def save_to_file(self):
        """保存日志到文件"""
        try:
            with open(self.log_file, 'w', encoding='utf-8') as f:
                f.write("\n".join(self.log_buffer))
            self.info(f"日志已保存到 {self.log_file}")
        except Exception as e:
            print(f"保存日志失败: {e}")
            
    def clear(self):
        """清空日志缓冲区"""
        self.log_buffer.clear()
        
    def set_log_level(self, level):
        """设置日志级别"""
        if level in self.log_levels:
            self.current_level = self.log_levels[level]
            
    def add_hidden_pattern(self, pattern):
        """添加隐藏模式"""
        self.hidden_patterns.append(pattern)
        
    def remove_hidden_pattern(self, pattern):
        """移除隐藏模式"""
        if pattern in self.hidden_patterns:
            self.hidden_patterns.remove(pattern)

    def set_console_output(self, enabled):
        """设置是否输出到控制台"""
        self.console_output = enabled

# 全局日志实例
debug_logger = DebugLogger()

def log_info(message):
    """记录信息日志"""
    debug_logger.info(message)

def log_error(message):
    """记录错误日志"""
    debug_logger.error(message)

def log_warning(message):
    """记录警告日志"""
    debug_logger.warning(message)

def log_debug(message):
    """记录调试日志"""
    debug_logger.debug(message)

def save_logs():
    """保存所有日志"""
    debug_logger.save_to_file()

def set_console_output(enabled):
    """设置是否输出到控制台"""
    debug_logger.set_console_output(enabled)

def set_log_level(level):
    """设置日志级别"""
    debug_logger.set_log_level(level)

def add_hidden_pattern(pattern):
    """添加隐藏模式"""
    debug_logger.add_hidden_pattern(pattern)

def remove_hidden_pattern(pattern):
    """移除隐藏模式"""
    debug_logger.remove_hidden_pattern(pattern)

@contextmanager
def log_exception(operation_name):
    """异常日志上下文管理器"""
    try:
        log_info(f"开始执行: {operation_name}")
        yield
        log_info(f"成功完成: {operation_name}")
    except Exception as e:
        log_error(f"执行失败: {operation_name} - {str(e)}")
        log_error(f"异常类型: {type(e).__name__}")
        import traceback
        log_error(f"异常堆栈: {traceback.format_exc()}")
        raise 