import tkinter as tk
from tkinter import messagebox
import base64
from urllib.parse import quote
import random
import string
import json
import os
from typing import Dict, List, Any


class EvasionConfig:
    """绕过方法配置管理类"""
    
    def __init__(self, config_file: str = "evasion_config。fwsyhhgf42a8swmd.json"):
        self.config_file = config_file
        self.config = self.load_config()
    
    def load_config(self) -> Dict[str, Any]:
        """加载配置文件"""
        default_config = {
            "evasion_methods": {
                "URL Encode": {
                    "enabled": True,
                    "description": "URL编码绕过",
                    "type": "encode"
                },
                "Base64 Encode": {
                    "enabled": True,
                    "description": "Base64编码绕过",
                    "type": "encode"
                },
                "Unicode Encode": {
                    "enabled": True,
                    "description": "Unicode编码绕过",
                    "type": "encode"
                },
                "Keyword Split": {
                    "enabled": True,
                    "description": "关键词分割绕过",
                    "type": "replace",
                    "replacements": {
                        "select": "sel/*RANDOM*/ect",
                        "union": "uni/*RANDOM*/on",
                        "and": "an/*RANDOM*/d"
                    }
                },
                "Angle Brackets Bypass": {
                    "enabled": True,
                    "description": "尖括号包裹绕过",
                    "type": "wrap",
                    "prefix": "<",
                    "suffix": ">"
                },
                "Single Quote Bypass": {
                    "enabled": True,
                    "description": "单引号绕过",
                    "type": "replace",
                    "replacements": {
                        "'": "SUBSTR('1', 1, 1)"
                    }
                },
                "Double Quote Bypass": {
                    "enabled": True,
                    "description": "双引号绕过",
                    "type": "replace",
                    "replacements": {
                        "\"": "\"\""
                    }
                },
                "AND/UNION Bypass": {
                    "enabled": True,
                    "description": "AND/UNION关键词绕过",
                    "type": "replace",
                    "replacements": {
                        "and": "&&",
                        "union": "UNI/*RANDOM*/ON"
                    }
                },
                "Comma Bypass": {
                    "enabled": True,
                    "description": "逗号绕过",
                    "type": "replace",
                    "replacements": {
                        ",": "||"
                    }
                },
                "Space Bypass": {
                    "enabled": True,
                    "description": "空格绕过",
                    "type": "replace",
                    "replacements": {
                        " ": "/**/"
                    }
                },
                "Dirty Data Bypass": {
                    "enabled": True,
                    "description": "脏数据干扰绕过",
                    "type": "custom"
                }
            },
            "random_string": {
                "min_length": 100,
                "max_length": 1000,
                "characters": "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789"
            },
            "ui_settings": {
                "window_title": "SQL WAF绕过工具",
                "window_size": "600x500",
                "columns_per_row": 3
            }
        }
        
        try:
            if os.path.exists(self.config_file):
                with open(self.config_file, 'r', encoding='utf-8') as f:
                    loaded_config = json.load(f)
                    # 合并配置，确保新字段有默认值
                    self.merge_configs(default_config, loaded_config)
                    return default_config
            else:
                # 创建默认配置文件
                self.save_config(default_config)
                return default_config
        except Exception as e:
            messagebox.showerror("配置错误", f"加载配置文件失败: {str(e)}，使用默认配置")
            return default_config
    
    def merge_configs(self, default: Dict, loaded: Dict):
        """递归合并配置"""
        for key, value in loaded.items():
            if key in default:
                if isinstance(value, dict) and isinstance(default[key], dict):
                    self.merge_configs(default[key], value)
                else:
                    default[key] = value
    
    def save_config(self, config: Dict[str, Any] = None):
        """保存配置文件"""
        try:
            with open(self.config_file, 'w', encoding='utf-8') as f:
                json.dump(config or self.config, f, ensure_ascii=False, indent=2)
        except Exception as e:
            messagebox.showerror("配置错误", f"保存配置文件失败: {str(e)}")
    
    def get_evasion_methods(self) -> Dict[str, Any]:
        """获取所有绕过方法配置"""
        return self.config.get("evasion_methods", {})
    
    def get_ui_settings(self) -> Dict[str, Any]:
        """获取UI设置"""
        return self.config.get("ui_settings", {})
    
    def get_random_settings(self) -> Dict[str, Any]:
        """获取随机字符串设置"""
        return self.config.get("random_string", {})


class SQLEvasionTool:
    def __init__(self, root):
        self.root = root
        self.config = EvasionConfig()
        
        # 应用UI配置
        ui_settings = self.config.get_ui_settings()
        self.root.title(ui_settings.get("window_title", "SQL WAF绕过工具"))
        self.root.geometry(ui_settings.get("window_size", "600x500"))
        
        self.evasion_methods_vars = {}
        self.setup_ui()
    
    def setup_ui(self):
        """设置用户界面"""
        # 输入SQL语句
        tk.Label(self.root, text="输入payload语句:").grid(row=0, column=0, padx=10, pady=10, sticky="e")
        self.payload_entry = tk.Entry(self.root, width=50)
        self.payload_entry.grid(row=0, column=1, padx=10, pady=10, columnspan=3)
        
        # 绕过方式
        tk.Label(self.root, text="绕过方式:").grid(row=1, column=0, padx=10, pady=10, sticky="e")
        
        # 从配置生成勾选框
        evasion_methods = self.config.get_evasion_methods()
        row = 2
        col = 1
        columns_per_row = self.config.get_ui_settings().get("columns_per_row", 3)
        
        for method_name, method_config in evasion_methods.items():
            var = tk.BooleanVar(value=method_config.get("enabled", True))
            self.evasion_methods_vars[method_name] = var
            
            # 添加描述信息到提示文本
            description = method_config.get("description", "")
            checkbutton = tk.Checkbutton(
                self.root, 
                text=f"{method_name}",
                variable=var
            )
            # 简单的提示（实际中可以添加更复杂的tooltip）
            if description:
                self.create_tooltip(checkbutton, description)
                
            checkbutton.grid(row=row, column=col, sticky="w", padx=10, pady=5)
            
            col += 1
            if col > columns_per_row:  # 每行指定数量的勾选框
                col = 1
                row += 1
        
        # 生成绕过后的语句
        self.generate_button = tk.Button(
            self.root, 
            text="生成绕过语句", 
            command=self.generate_evasion
        )
        self.generate_button.grid(row=row + 1, column=0, columnspan=4, pady=10, sticky="ew")
        
        # 显示结果
        tk.Label(self.root, text="绕过结果:").grid(row=row + 2, column=0, padx=10, pady=5, sticky="w")
        self.result_text = tk.Text(self.root, height=12, width=60)
        self.result_text.grid(row=row + 3, column=0, columnspan=4, padx=10, pady=10, sticky="nsew")
        
        # 添加滚动条
        scrollbar = tk.Scrollbar(self.root, command=self.result_text.yview)
        scrollbar.grid(row=row + 3, column=4, sticky="ns")
        self.result_text.config(yscrollcommand=scrollbar.set)
        
        # 设置行和列的权重，使界面更灵活
        for i in range(5):
            self.root.grid_columnconfigure(i, weight=1)
        for i in range(row + 4):
            self.root.grid_rowconfigure(i, weight=1)
    
    def create_tooltip(self, widget, text):
        """创建简单的提示信息"""
        def on_enter(event):
            widget.config(relief="sunken")
        
        def on_leave(event):
            widget.config(relief="raised")
        
        widget.bind("<Enter>", on_enter)
        widget.bind("<Leave>", on_leave)
        # 在实际应用中可以使用更复杂的tooltip实现
    
    def generate_evasion(self):
        """生成绕过语句"""
        original_payload = self.payload_entry.get()
        if not original_payload:
            messagebox.showerror("错误", "请输入正确的SQL语句!")
            return
        
        evasion_results = []
        selected_methods = []
        
        for method_name, var in self.evasion_methods_vars.items():
            if var.get():
                selected_methods.append(method_name)
                result = self.apply_evasion(original_payload, method_name)
                evasion_results.append(f"【{method_name}】\n{result}\n{'-'*50}")
        
        self.result_text.delete(1.0, tk.END)
        if evasion_results:
            self.result_text.insert(tk.END, f"原始payload: {original_payload}\n\n")
            for result in evasion_results:
                self.result_text.insert(tk.END, result + "\n\n")
        else:
            self.result_text.insert(tk.END, "请至少选择一种绕过方式!")
    
    def apply_evasion(self, payload: str, method_name: str) -> str:
        """应用具体的绕过方法"""
        method_config = self.config.get_evasion_methods().get(method_name, {})
        method_type = method_config.get("type", "")
        
        try:
            if method_type == "encode":
                return self.apply_encode(payload, method_name)
            elif method_type == "replace":
                return self.apply_replace(payload, method_config)
            elif method_type == "wrap":
                return self.apply_wrap(payload, method_config)
            elif method_type == "custom":
                return self.apply_custom(payload, method_name)
            else:
                return f"未知的绕过类型: {method_type}"
        except Exception as e:
            return f"应用绕过方法时出错: {str(e)}"
    
    def apply_encode(self, payload: str, method_name: str) -> str:
        """应用编码类型的绕过"""
        if method_name == "URL Encode":
            return quote(payload)
        elif method_name == "Base64 Encode":
            return base64.b64encode(payload.encode()).decode()
        elif method_name == "Unicode Encode":
            return ''.join([f'%u{ord(c):04x}' for c in payload])
        else:
            return payload
    
    def apply_replace(self, payload: str, method_config: Dict) -> str:
        """应用替换类型的绕过"""
        result = payload
        replacements = method_config.get("replacements", {})
        
        for target, replacement in replacements.items():
            # 处理随机字符串替换
            if "RANDOM" in replacement:
                random_str = self.generate_random_string()
                replacement = replacement.replace("RANDOM", random_str)
            result = result.replace(target, replacement)
        
        return result
    
    def apply_wrap(self, payload: str, method_config: Dict) -> str:
        """应用包装类型的绕过"""
        prefix = method_config.get("prefix", "")
        suffix = method_config.get("suffix", "")
        return f"{prefix}{payload}{suffix}"
    
    def apply_custom(self, payload: str, method_name: str) -> str:
        """应用自定义类型的绕过"""
        if method_name == "Dirty Data Bypass":
            return self.apply_dirty_data(payload)
        else:
            return payload
    
    def apply_dirty_data(self, payload: str) -> str:
        """应用脏数据干扰"""
        random_str = self.generate_random_string()
        return f"{random_str}&&{payload}"
    
    def generate_random_string(self) -> str:
        """生成随机字符串"""
        random_settings = self.config.get_random_settings()
        min_len = random_settings.get("min_length", 100)
        max_len = random_settings.get("max_length", 1000)
        chars = random_settings.get("characters", string.ascii_letters + string.digits)
        
        length = random.randint(min_len, max_len)
        return ''.join(random.choices(chars, k=length))


def main():
    root = tk.Tk()
    app = SQLEvasionTool(root)
    root.mainloop()


if __name__ == '__main__':
    main()