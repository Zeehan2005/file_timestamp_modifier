import customtkinter as ctk
from tkinter import filedialog, messagebox
from datetime import datetime
import os
import stat
from pathlib import Path
import platform

class FileTimestampModifier:
    def __init__(self, root):
        self.root = root
        self.root.title("文件时间戳修改工具")
        self.root.geometry("700x850")
        self.root.resizable(False, False)
        
        # 设置主题
        ctk.set_appearance_mode("system")  # 跟随系统
        ctk.set_default_color_theme("blue")
        
        self.selected_file = None
        self.original_times = {}  # 存储原始时间用于撤销
        self.setup_ui()
    
    def get_colors(self):
        """根据外观模式返回颜色配置"""
        is_dark = ctk.get_appearance_mode() == "Dark"
        
        colors = {
            'frame_bg': "#1a1a1a" if is_dark else "#f0f0f0",
            'title_text': "#00A8FF" if is_dark else "#0078D4",
            'path_text': "#888888" if is_dark else "#666666",
            'info_text': "#CCCCCC" if is_dark else "#333333",
            'primary_btn': "#0096FF",
            'primary_hover': "#0077CC",
            'success_btn': "#00C86B",
            'success_hover': "#00A856",
            'orange_btn': "#FF9500",
            'orange_hover': "#E08700",
            'gray_btn': "#666666" if is_dark else "#999999",
            'gray_hover': "#555555" if is_dark else "#777777",
            'success_text': "#00C86B",
            'error_text': "#FF6B6B",
        }
        return colors
        
    def setup_ui(self):
        """设置用户界面"""
        colors = self.get_colors()
        
        # 标题
        title_label = ctk.CTkLabel(
            self.root, 
            text="文件时间戳修改工具", 
            font=("微软雅黑", 24, "bold"),
            text_color=colors['title_text']
        )
        title_label.pack(pady=20)
        
        # 文件选择框架
        file_frame = ctk.CTkFrame(self.root, fg_color=colors['frame_bg'], corner_radius=10)
        file_frame.pack(padx=20, pady=10, fill="x")
        
        file_label = ctk.CTkLabel(file_frame, text="选择文件：", font=("微软雅黑", 12, "bold"))
        file_label.pack(anchor="w", padx=15, pady=(10, 5))
        
        button_frame = ctk.CTkFrame(file_frame, fg_color="transparent")
        button_frame.pack(padx=15, pady=(5, 10), fill="x")
        
        self.file_path_label = ctk.CTkLabel(
            button_frame,
            text="未选择文件",
            font=("微软雅黑", 10),
            text_color=colors['path_text']
        )
        self.file_path_label.pack(side="left", padx=(0, 10), fill="x", expand=True)
        
        select_btn = ctk.CTkButton(
            button_frame,
            text="浏览...",
            command=self.select_file,
            width=80,
            font=("微软雅黑", 11),
            fg_color=colors['primary_btn'],
            hover_color=colors['primary_hover']
        )
        select_btn.pack(side="right")
        
        # 从文件复制时间戳按钮
        copy_btn = ctk.CTkButton(
            button_frame,
            text="📋 从文件复制时间戳",
            command=self.copy_timestamps_from_file,
            width=140,
            font=("微软雅黑", 10),
            fg_color=colors['orange_btn'],
            hover_color=colors['orange_hover']
        )
        copy_btn.pack(side="right", padx=(0, 10))
        
        # 时间信息显示框架
        time_info_frame = ctk.CTkFrame(self.root, fg_color=colors['frame_bg'], corner_radius=10)
        time_info_frame.pack(padx=20, pady=10, fill="x")
        
        time_info_label = ctk.CTkLabel(
            time_info_frame,
            text="文件当前信息：",
            font=("微软雅黑", 12, "bold")
        )
        time_info_label.pack(anchor="w", padx=15, pady=(10, 5))
        
        info_content_frame = ctk.CTkFrame(time_info_frame, fg_color="transparent")
        info_content_frame.pack(padx=15, pady=(5, 10), fill="x")
        
        self.access_time_label = ctk.CTkLabel(
            info_content_frame,
            text="访问时间：--",
            font=("微软雅黑", 10),
            text_color=colors['info_text']
        )
        self.access_time_label.pack(anchor="w", pady=3)
        
        self.modify_time_label = ctk.CTkLabel(
            info_content_frame,
            text="修改时间：--",
            font=("微软雅黑", 10),
            text_color=colors['info_text']
        )
        self.modify_time_label.pack(anchor="w", pady=3)
        
        self.create_time_label = ctk.CTkLabel(
            info_content_frame,
            text="创建时间：--",
            font=("微软雅黑", 10),
            text_color=colors['info_text']
        )
        self.create_time_label.pack(anchor="w", pady=3)
        
        # 编辑日期时间框架
        edit_frame = ctk.CTkFrame(self.root, fg_color=colors['frame_bg'], corner_radius=10)
        edit_frame.pack(padx=20, pady=10, fill="x")
        
        edit_label = ctk.CTkLabel(
            edit_frame,
            text="编辑文件时间：",
            font=("微软雅黑", 12, "bold")
        )
        edit_label.pack(anchor="w", padx=15, pady=(10, 10))
        
        # 访问时间编辑
        access_edit_frame = ctk.CTkFrame(edit_frame, fg_color="transparent")
        access_edit_frame.pack(padx=15, pady=5, fill="x")
        
        access_label = ctk.CTkLabel(access_edit_frame, text="访问时间：", font=("微软雅黑", 10, "bold"))
        access_label.pack(side="left", padx=(0, 10))
        
        self.access_date_entry = ctk.CTkEntry(
            access_edit_frame,
            placeholder_text="YYYY-MM-DD",
            font=("微软雅黑", 10),
            width=130
        )
        self.access_date_entry.pack(side="left", padx=5)
        
        self.access_time_entry = ctk.CTkEntry(
            access_edit_frame,
            placeholder_text="HH:MM:SS",
            font=("微软雅黑", 10),
            width=130
        )
        self.access_time_entry.pack(side="left", padx=5)
        
        # 修改时间编辑
        modify_edit_frame = ctk.CTkFrame(edit_frame, fg_color="transparent")
        modify_edit_frame.pack(padx=15, pady=5, fill="x")
        
        modify_label = ctk.CTkLabel(modify_edit_frame, text="修改时间：", font=("微软雅黑", 10, "bold"))
        modify_label.pack(side="left", padx=(0, 10))
        
        self.modify_date_entry = ctk.CTkEntry(
            modify_edit_frame,
            placeholder_text="YYYY-MM-DD",
            font=("微软雅黑", 10),
            width=130
        )
        self.modify_date_entry.pack(side="left", padx=5)
        
        self.modify_time_entry = ctk.CTkEntry(
            modify_edit_frame,
            placeholder_text="HH:MM:SS",
            font=("微软雅黑", 10),
            width=130
        )
        self.modify_time_entry.pack(side="left", padx=5)
        
        # 创建时间编辑
        create_edit_frame = ctk.CTkFrame(edit_frame, fg_color="transparent")
        create_edit_frame.pack(padx=15, pady=(5, 10), fill="x")
        
        create_label = ctk.CTkLabel(create_edit_frame, text="创建时间：", font=("微软雅黑", 10, "bold"))
        create_label.pack(side="left", padx=(0, 10))
        
        self.create_date_entry = ctk.CTkEntry(
            create_edit_frame,
            placeholder_text="YYYY-MM-DD",
            font=("微软雅黑", 10),
            width=130
        )
        self.create_date_entry.pack(side="left", padx=5)
        
        self.create_time_entry = ctk.CTkEntry(
            create_edit_frame,
            placeholder_text="HH:MM:SS",
            font=("微软雅黑", 10),
            width=130
        )
        self.create_time_entry.pack(side="left", padx=5)
        
        # 操作按钮框架
        button_frame = ctk.CTkFrame(self.root, fg_color="transparent")
        button_frame.pack(padx=20, pady=20, fill="x")
        
        # 一键统一设置按钮
        uniform_btn = ctk.CTkButton(
            button_frame,
            text="✓ 全部设置为与修改时间一致",
            command=self.set_all_times_uniform,
            font=("微软雅黑", 11, "bold"),
            fg_color=colors['success_btn'],
            hover_color=colors['success_hover'],
            height=40
        )
        uniform_btn.pack(pady=(0, 10), fill="x")
        
        # 底部按钮
        bottom_button_frame = ctk.CTkFrame(button_frame, fg_color="transparent")
        bottom_button_frame.pack(fill="x", pady=(10, 0))
        
        save_btn = ctk.CTkButton(
            bottom_button_frame,
            text="💾 保存修改",
            command=self.save_modifications,
            font=("微软雅黑", 11, "bold"),
            fg_color=colors['primary_btn'],
            hover_color=colors['primary_hover'],
            height=40
        )
        save_btn.pack(side="left", fill="both", expand=True, padx=(0, 5))
        
        undo_btn = ctk.CTkButton(
            bottom_button_frame,
            text="↶ 撤销",
            command=self.undo_changes,
            font=("微软雅黑", 11),
            fg_color=colors['gray_btn'],
            hover_color=colors['gray_hover'],
            height=40
        )
        undo_btn.pack(side="right", fill="both", expand=True, padx=(5, 0))
        
        # 状态标签
        self.status_label = ctk.CTkLabel(
            self.root,
            text="",
            font=("微软雅黑", 10),
            text_color=colors['path_text']
        )
        self.status_label.pack(pady=(0, 10))
        
    def select_file(self):
        """选择文件"""
        file_path = filedialog.askopenfilename(
            title="选择要修改的文件",
            filetypes=[("所有文件", "*.*")]
        )
        if file_path:
            self.selected_file = file_path
            # 显示完整路径
            self.file_path_label.configure(text=file_path)
            
            # 获取当前文件的时间信息
            try:
                stat_info = os.stat(file_path)
                
                # 获取各个时间
                atime = datetime.fromtimestamp(stat_info.st_atime)
                mtime = datetime.fromtimestamp(stat_info.st_mtime)
                # 存储原始时间用于撤销
                self.original_times = {
                    'atime': stat_info.st_atime,
                    'mtime': stat_info.st_mtime
                }
                
                # 更新时间显示
                self.access_time_label.configure(
                    text=f"访问时间：{atime.strftime('%Y-%m-%d %H:%M:%S')}"
                )
                self.modify_time_label.configure(
                    text=f"修改时间：{mtime.strftime('%Y-%m-%d %H:%M:%S')}"
                )
                
                # Windows上尝试获取创建时间
                if platform.system() == 'Windows':
                    try:
                        ctime = datetime.fromtimestamp(stat_info.st_birthtime)
                        self.create_time_label.configure(
                            text=f"创建时间：{ctime.strftime('%Y-%m-%d %H:%M:%S')}"
                        )
                        self.original_times['birthtime'] = stat_info.st_birthtime
                    except:
                        self.create_time_label.configure(
                            text=f"创建时间：{mtime.strftime('%Y-%m-%d %H:%M:%S')}"
                        )
                        ctime = mtime
                else:
                    self.create_time_label.configure(
                        text="创建时间：不支持（仅Windows）"
                    )
                    ctime = mtime
                
                # 填充编辑框
                self.access_date_entry.delete(0, "end")
                self.access_date_entry.insert(0, atime.strftime("%Y-%m-%d"))
                self.access_time_entry.delete(0, "end")
                self.access_time_entry.insert(0, atime.strftime("%H:%M:%S"))
                
                self.modify_date_entry.delete(0, "end")
                self.modify_date_entry.insert(0, mtime.strftime("%Y-%m-%d"))
                self.modify_time_entry.delete(0, "end")
                self.modify_time_entry.insert(0, mtime.strftime("%H:%M:%S"))
                
                self.create_date_entry.delete(0, "end")
                self.create_date_entry.insert(0, ctime.strftime("%Y-%m-%d"))
                self.create_time_entry.delete(0, "end")
                self.create_time_entry.insert(0, ctime.strftime("%H:%M:%S"))
                
                self.update_status(f"已选择：{Path(file_path).name}")
            except Exception as e:
                self.update_status(f"错误：{str(e)}", error=True)
    
    def copy_timestamps_from_file(self):
        """从另一个文件复制时间戳"""
        source_file = filedialog.askopenfilename(
            title="选择要复制时间戳的源文件",
            filetypes=[("所有文件", "*.*")]
        )
        
        if not source_file:
            return
        
        try:
            stat_info = os.stat(source_file)
            
            # 获取源文件的时间戳
            atime = datetime.fromtimestamp(stat_info.st_atime)
            mtime = datetime.fromtimestamp(stat_info.st_mtime)
            
            # Windows上尝试获取创建时间
            if platform.system() == 'Windows':
                try:
                    ctime = datetime.fromtimestamp(stat_info.st_birthtime)
                except:
                    ctime = mtime
            else:
                ctime = mtime
            
            # 填充编辑框
            self.access_date_entry.delete(0, "end")
            self.access_date_entry.insert(0, atime.strftime("%Y-%m-%d"))
            self.access_time_entry.delete(0, "end")
            self.access_time_entry.insert(0, atime.strftime("%H:%M:%S"))
            
            self.modify_date_entry.delete(0, "end")
            self.modify_date_entry.insert(0, mtime.strftime("%Y-%m-%d"))
            self.modify_time_entry.delete(0, "end")
            self.modify_time_entry.insert(0, mtime.strftime("%H:%M:%S"))
            
            self.create_date_entry.delete(0, "end")
            self.create_date_entry.insert(0, ctime.strftime("%Y-%m-%d"))
            self.create_time_entry.delete(0, "end")
            self.create_time_entry.insert(0, ctime.strftime("%H:%M:%S"))
            
            self.update_status(f"✓ 已从 {Path(source_file).name} 复制时间戳", error=False)
            messagebox.showinfo("成功", f"已从 {Path(source_file).name} 成功复制时间戳！")
            
        except Exception as e:
            self.update_status(f"✗ 复制失败：{str(e)}", error=True)
            messagebox.showerror("复制失败", f"无法复制文件时间戳：{str(e)}")
    

    def set_all_times_uniform(self):
        """全部设置为与修改时间一致"""
        if not self.selected_file:
            messagebox.showwarning("提示", "请先选择文件！")
            return
        
        # 获取修改时间的值
        try:
            modify_date = self.modify_date_entry.get().strip()
            modify_time = self.modify_time_entry.get().strip()
            
            if not modify_date or not modify_time:
                messagebox.showerror("错误", "修改时间不能为空！")
                return
            
            dt = datetime.strptime(f"{modify_date} {modify_time}", "%Y-%m-%d %H:%M:%S")
        except ValueError as e:
            messagebox.showerror("日期时间错误", f"日期或时间格式不正确：{str(e)}")
            return
        
        try:
            # 获取时间戳
            timestamp = dt.timestamp()
            
            # 修改访问时间和修改时间
            os.utime(self.selected_file, (timestamp, timestamp))
            
            # 如果是Windows，修改创建时间
            if platform.system() == 'Windows':
                self.set_windows_creation_time(self.selected_file, dt)
            
            # 更新所有输入框
            self.access_date_entry.delete(0, "end")
            self.access_date_entry.insert(0, dt.strftime("%Y-%m-%d"))
            self.access_time_entry.delete(0, "end")
            self.access_time_entry.insert(0, dt.strftime("%H:%M:%S"))
            
            self.create_date_entry.delete(0, "end")
            self.create_date_entry.insert(0, dt.strftime("%Y-%m-%d"))
            self.create_time_entry.delete(0, "end")
            self.create_time_entry.insert(0, dt.strftime("%H:%M:%S"))
            
            # 更新显示
            self.access_time_label.configure(
                text=f"访问时间：{dt.strftime('%Y-%m-%d %H:%M:%S')}"
            )
            self.modify_time_label.configure(
                text=f"修改时间：{dt.strftime('%Y-%m-%d %H:%M:%S')}"
            )
            self.create_time_label.configure(
                text=f"创建时间：{dt.strftime('%Y-%m-%d %H:%M:%S')}"
            )
            
            self.update_status(f"✓ 已成功将所有时间戳设置为修改时间一致", error=False)
            messagebox.showinfo("成功", f"文件 {Path(self.selected_file).name} 的所有时间戳已设置为与修改时间一致！")
            
        except Exception as e:
            self.update_status(f"✗ 修改失败：{str(e)}", error=True)
            messagebox.showerror("修改失败", f"无法修改文件时间戳：{str(e)}")
    
    def save_modifications(self):
        """保存所有修改"""
        if not self.selected_file:
            messagebox.showwarning("提示", "请先选择文件！")
            return
        
        try:
            # 获取访问时间
            access_date = self.access_date_entry.get().strip()
            access_time = self.access_time_entry.get().strip()
            
            # 获取修改时间
            modify_date = self.modify_date_entry.get().strip()
            modify_time = self.modify_time_entry.get().strip()
            
            # 获取创建时间
            create_date = self.create_date_entry.get().strip()
            create_time = self.create_time_entry.get().strip()
            
            if not all([access_date, access_time, modify_date, modify_time, create_date, create_time]):
                messagebox.showerror("错误", "所有时间字段都不能为空！")
                return
            
            # 解析时间
            try:
                atime_dt = datetime.strptime(f"{access_date} {access_time}", "%Y-%m-%d %H:%M:%S")
                mtime_dt = datetime.strptime(f"{modify_date} {modify_time}", "%Y-%m-%d %H:%M:%S")
                ctime_dt = datetime.strptime(f"{create_date} {create_time}", "%Y-%m-%d %H:%M:%S")
            except ValueError as e:
                messagebox.showerror("日期时间错误", f"日期或时间格式不正确：{str(e)}")
                return
            
            # 应用修改
            atime_stamp = atime_dt.timestamp()
            mtime_stamp = mtime_dt.timestamp()
            
            os.utime(self.selected_file, (atime_stamp, mtime_stamp))
            
            # 如果是Windows，修改创建时间
            if platform.system() == 'Windows':
                self.set_windows_creation_time(self.selected_file, ctime_dt)
            
            # 更新显示
            self.access_time_label.configure(
                text=f"访问时间：{atime_dt.strftime('%Y-%m-%d %H:%M:%S')}"
            )
            self.modify_time_label.configure(
                text=f"修改时间：{mtime_dt.strftime('%Y-%m-%d %H:%M:%S')}"
            )
            self.create_time_label.configure(
                text=f"创建时间：{ctime_dt.strftime('%Y-%m-%d %H:%M:%S')}"
            )
            
            self.update_status(f"✓ 已成功保存所有时间修改", error=False)
            messagebox.showinfo("成功", f"文件 {Path(self.selected_file).name} 的时间已成功修改！")
            
        except Exception as e:
            self.update_status(f"✗ 保存失败：{str(e)}", error=True)
            messagebox.showerror("保存失败", f"无法保存文件时间戳修改：{str(e)}")
    
    def set_windows_creation_time(self, filepath, dt):
        """设置Windows文件创建时间"""
        try:
            import ctypes
            import struct
            
            # FILETIME结构：从1601年1月1日到指定日期的100纳秒数
            timestamp = int((dt.timestamp() + 11644473600) * 10000000)
            
            ctime_data = struct.pack('<Q', timestamp)
            
            handle = ctypes.windll.kernel32.CreateFileW(
                filepath,
                256,  # FILE_WRITE_ATTRIBUTES
                0,
                None,
                3,  # OPEN_EXISTING
                0,
                None
            )
            
            if handle == -1:
                return False
            
            ctypes.windll.kernel32.SetFileTime(
                handle,
                ctypes.c_char_p(ctime_data),
                None,
                None
            )
            ctypes.windll.kernel32.CloseHandle(handle)
            return True
        except Exception as e:
            print(f"设置创建时间失败：{e}")
            return False
    
    def undo_changes(self):
        """撤销修改"""
        if not self.selected_file:
            messagebox.showwarning("提示", "请先选择文件！")
            return
        
        if not self.original_times:
            messagebox.showwarning("提示", "没有可撤销的修改记录！")
            return
        
        try:
            # 恢复原始时间
            atime = self.original_times.get('atime')
            mtime = self.original_times.get('mtime')
            
            if atime is not None and mtime is not None:
                os.utime(self.selected_file, (atime, mtime))
                
                # 恢复Windows创建时间
                if platform.system() == 'Windows' and 'birthtime' in self.original_times:
                    original_dt = datetime.fromtimestamp(self.original_times['birthtime'])
                    self.set_windows_creation_time(self.selected_file, original_dt)
                
                # 更新显示和输入框
                atime_dt = datetime.fromtimestamp(atime)
                mtime_dt = datetime.fromtimestamp(mtime)
                ctime_dt = datetime.fromtimestamp(self.original_times.get('birthtime', mtime))
                
                self.access_time_label.configure(
                    text=f"访问时间：{atime_dt.strftime('%Y-%m-%d %H:%M:%S')}"
                )
                self.modify_time_label.configure(
                    text=f"修改时间：{mtime_dt.strftime('%Y-%m-%d %H:%M:%S')}"
                )
                self.create_time_label.configure(
                    text=f"创建时间：{ctime_dt.strftime('%Y-%m-%d %H:%M:%S')}"
                )
                
                # 更新输入框
                self.access_date_entry.delete(0, "end")
                self.access_date_entry.insert(0, atime_dt.strftime("%Y-%m-%d"))
                self.access_time_entry.delete(0, "end")
                self.access_time_entry.insert(0, atime_dt.strftime("%H:%M:%S"))
                
                self.modify_date_entry.delete(0, "end")
                self.modify_date_entry.insert(0, mtime_dt.strftime("%Y-%m-%d"))
                self.modify_time_entry.delete(0, "end")
                self.modify_time_entry.insert(0, mtime_dt.strftime("%H:%M:%S"))
                
                self.create_date_entry.delete(0, "end")
                self.create_date_entry.insert(0, ctime_dt.strftime("%Y-%m-%d"))
                self.create_time_entry.delete(0, "end")
                self.create_time_entry.insert(0, ctime_dt.strftime("%H:%M:%S"))
                
                self.update_status("✓ 已成功撤销修改", error=False)
                messagebox.showinfo("成功", "文件的时间戳已恢复到原始状态！")
            else:
                messagebox.showwarning("提示", "原始时间数据不完整！")
        except Exception as e:
            self.update_status(f"✗ 撤销失败：{str(e)}", error=True)
            messagebox.showerror("撤销失败", f"无法撤销文件修改：{str(e)}")
    
    def update_status(self, message, error=False):
        """更新状态标签"""
        colors = self.get_colors()
        color = colors['error_text'] if error else colors['success_text']
        self.status_label.configure(text=message, text_color=color)


def main():
    root = ctk.CTk()
    app = FileTimestampModifier(root)
    root.mainloop()


if __name__ == "__main__":
    main()
