#!/usr/bin/env python3
"""
🎨 STYLED OS SIMULATOR
Modern UI with Custom Color Schemes
Dark Mode: Red Crayola + Gunmetal
Light Mode: Ghost White + Persian Indigo
"""

import tkinter as tk
from tkinter import ttk, messagebox
import platform
import sys

class StyledOS:
    def __init__(self, root):
        self.root = root
        self.root.title("🖥️ OS Simulator - Phase 1")
        self.root.geometry("900x750")
        
        # Color Schemes
        self.schemes = {
            'light': {
                'bg': '#E8E8E8',           # Light Gray
                'primary': '#6A5ACD',      # Periwinkle (light blue)
                'secondary': '#8B7AB8',    # Lighter Periwinkle
                'accent': '#F5F5F5',       # Off White
                'text': '#000000',         # Black text
                'text_light': '#000000',   # Black text for buttons
                'card': '#D3D3D3',         # Light gray cards
                'button_bg': '#C8C8C8',    # Medium gray buttons
                'display_bg': '#F0F0F0',   # Very light display
                'border': '#6A5ACD',       # Periwinkle border
                'hover': '#B8B8B8',        # Light gray hover
            },
            'dark': {
                'bg': '#1A1A1A',           # Black
                'primary': '#DC143C',      # Crimson (dark red)
                'secondary': '#8B0000',    # Dark Red
                'accent': '#F5F5F5',       # Off White
                'text': '#FFFFFF',         # White text
                'text_light': '#FFFFFF',   # White text for buttons
                'card': '#2D2D2D',         # Dark gray cards
                'button_bg': '#404040',    # Dark gray buttons
                'display_bg': '#0D0D0D',   # Very dark display
                'border': '#DC143C',       # Crimson border
                'hover': '#555555',        # Medium gray hover
            }
        }
        
        # Start with light mode
        self.current_mode = 'light'
        self.colors = self.schemes[self.current_mode]
        
        # Variables
        self.current_result = tk.StringVar(value="0")
        self.input_text = tk.StringVar()
        self.history = []
        
        self.create_ui()
        self.center_window()
    
    def toggle_theme(self):
        """Toggle between light and dark mode"""
        self.current_mode = 'dark' if self.current_mode == 'light' else 'light'
        self.colors = self.schemes[self.current_mode]
        
        # Update all widgets
        self.update_theme()
    
    def update_theme(self):
        """Update all widget colors based on current theme"""
        c = self.colors
        
        # Root
        self.root.configure(bg=c['bg'])
        
        # Header
        self.header.configure(bg=c['primary'])
        self.header_text.configure(bg=c['primary'], fg=c['text_light'])
        self.theme_btn.configure(bg=c['accent'], fg=c['text_light'])
        
        # Main frame
        self.main_frame.configure(bg=c['bg'])
        
        # Recreate buttons with new colors
        self.recreate_buttons()
        
        # Input frame
        self.input_frame.configure(bg=c['card'])
        self.input_label.configure(bg=c['card'], fg=c['primary'])
        self.input_entry.configure(bg=c['display_bg'], fg=c['text'], 
                                   insertbackground=c['primary'])
        
        # Result frame
        self.result_frame.configure(bg=c['card'])
        self.result_label.configure(bg=c['card'], fg=c['primary'])
        self.result_display.configure(bg=c['card'], fg=c['accent'])
        
        # History frame
        self.history_frame.configure(bg=c['card'])
        self.history_label.configure(bg=c['card'], fg=c['primary'])
        self.history_text.configure(bg=c['display_bg'], fg=c['text'])
        
        # Button frame
        self.button_frame.configure(bg=c['bg'])
        self.btn_label.configure(bg=c['bg'], fg=c['text'])
    
    def recreate_buttons(self):
        """Recreate buttons with updated colors"""
        c = self.colors
        
        # Clear existing buttons
        for widget in self.button_frame.winfo_children():
            if isinstance(widget, tk.Frame):
                for child in widget.winfo_children():
                    if isinstance(child, tk.Button):
                        child.destroy()
        
        # Recreate arithmetic buttons
        arith_frame = None
        for widget in self.button_frame.winfo_children():
            if isinstance(widget, tk.Frame):
                arith_frame = widget
                break
        
        if arith_frame:
            arith_ops = [
                ('➕ ADD', '+', c['primary']),
                ('➖ SUB', '-', c['accent']),
                ('✖️ MUL', '*', c['secondary']),
                ('➗ DIV', '/', c['primary'])
            ]
            
            for text, op, color in arith_ops:
                btn = tk.Button(arith_frame, text=text,
                              font=('Segoe UI', 11, 'bold'),
                              bg=color, fg=c['text_light'],
                              relief=tk.RAISED, bd=3,
                              padx=15, pady=10,
                              command=lambda o=op: self.add_operator_and_focus(o))
                btn.pack(side=tk.LEFT, padx=5)
        
        # Recreate logical buttons
        logic_frame = None
        for widget in self.button_frame.winfo_children():
            if isinstance(widget, tk.Frame) and widget != arith_frame:
                logic_frame = widget
                break
        
        if logic_frame:
            logic_ops = [
                ('🔗 AND', '&', c['secondary']),
                ('🔀 OR', '|', c['primary']),
                ('🔄 XOR', '^', c['accent']),
                ('🔁 NOT', '~', c['secondary'])
            ]
            
            for text, op, color in logic_ops:
                btn = tk.Button(logic_frame, text=text,
                              font=('Segoe UI', 11, 'bold'),
                              bg=color, fg=c['text_light'],
                              relief=tk.RAISED, bd=3,
                              padx=15, pady=10,
                              command=lambda o=op: self.add_operator_and_focus(o))
                btn.pack(side=tk.LEFT, padx=5)
    
    def create_ui(self):
        c = self.colors
        
        # Header with theme toggle
        self.header = tk.Frame(self.root, bg=c['primary'], height=70)
        self.header.pack(fill=tk.X)
        self.header.pack_propagate(False)
        
        self.header_text = tk.Label(self.header, 
                                  text="🖥️ OS Simulator - Phase 1",
                                  font=('Segoe UI', 20, 'bold'),
                                  bg=c['primary'], fg=c['text_light'])
        self.header_text.pack(side=tk.LEFT, pady=20, padx=30)
        
        # Theme toggle button
        self.theme_btn = tk.Button(self.header,
                                 text="🌙 Dark Mode" if self.current_mode == 'light' else "☀️ Light Mode",
                                 font=('Segoe UI', 11, 'bold'),
                                 bg=c['accent'], fg=c['text_light'],
                                 relief=tk.RAISED, bd=2,
                                 command=self.toggle_theme)
        self.theme_btn.pack(side=tk.RIGHT, pady=20, padx=30)
        
        # Main content
        self.main_frame = tk.Frame(self.root, bg=c['bg'])
        self.main_frame.pack(fill=tk.BOTH, expand=True, padx=30, pady=25)
        
        # Input section
        self.input_frame = tk.LabelFrame(self.main_frame, text=" Enter Expression ",
                                         font=('Segoe UI', 13, 'bold'),
                                         bg=c['card'], fg=c['primary'],
                                         relief=tk.SOLID, bd=2)
        self.input_frame.pack(fill=tk.X, pady=15)
        
        inner_input = tk.Frame(self.input_frame, bg=c['card'])
        inner_input.pack(padx=20, pady=15, fill=tk.X)
        
        self.input_label = tk.Label(inner_input, text="Expression:",
                                  font=('Segoe UI', 11),
                                  bg=c['card'], fg=c['text'])
        self.input_label.pack(anchor='w')
        
        self.input_entry = tk.Entry(inner_input,
                                  textvariable=self.input_text,
                                  font=('Consolas', 16),
                                  bg=c['display_bg'], fg=c['text'],
                                  relief=tk.SOLID, bd=2,
                                  insertbackground=c['primary'])
        self.input_entry.pack(fill=tk.X, pady=8)
        self.input_entry.bind('<Return>', lambda e: self.calculate())
        self.input_entry.bind('<Button-1>', lambda e: self.input_entry.focus())
        
        # Examples
        examples = tk.Label(inner_input,
                          text="💡 Examples: 10+20 | 15-5 | 6*7 | 20/4 | 15&5 | 12|3 | 10^5 | ~100",
                          font=('Segoe UI', 9),
                          bg=c['card'], fg=c['secondary'])
        examples.pack(anchor='w')
        
        # Operation buttons
        self.button_frame = tk.Frame(self.main_frame, bg=c['bg'])
        self.button_frame.pack(fill=tk.X, pady=10)
        
        # Arithmetic section
        self.btn_label = tk.Label(self.button_frame, text="Arithmetic Operations",
                                 font=('Segoe UI', 12, 'bold'),
                                 bg=c['bg'], fg=c['text'])
        self.btn_label.pack(anchor='w', pady=(0, 10))
        
        arith_frame = tk.Frame(self.button_frame, bg=c['bg'])
        arith_frame.pack(fill=tk.X)
        
        arith_ops = [
            ('➕ ADD', '+', c['primary']),
            ('➖ SUB', '-', c['secondary']),
            ('✖️ MUL', '*', c['primary']),
            ('➗ DIV', '/', c['accent'])
        ]
        
        for text, op, color in arith_ops:
            btn = tk.Button(arith_frame, text=text,
                          font=('Segoe UI', 11, 'bold'),
                          bg=color, fg=c['text_light'],
                          relief=tk.RAISED, bd=3,
                          padx=15, pady=10,
                          command=lambda o=op: self.add_operator(o))
            btn.pack(side=tk.LEFT, padx=5)
        
        # Logical section
        logic_label = tk.Label(self.button_frame, text="Logical Operations",
                             font=('Segoe UI', 12, 'bold'),
                             bg=c['bg'], fg=c['text'])
        logic_label.pack(anchor='w', pady=(20, 10))
        
        logic_frame = tk.Frame(self.button_frame, bg=c['bg'])
        logic_frame.pack(fill=tk.X)
        
        logic_ops = [
            ('🔗 AND', '&', c['secondary']),
            ('🔀 OR', '|', c['primary']),
            ('🔄 XOR', '^', c['secondary']),
            ('🔁 NOT', '~', c['accent'])
        ]
        
        for text, op, color in logic_ops:
            btn = tk.Button(logic_frame, text=text,
                          font=('Segoe UI', 11, 'bold'),
                          bg=color, fg=c['text_light'],
                          relief=tk.RAISED, bd=3,
                          padx=15, pady=10,
                          command=lambda o=op: self.add_operator(o))
            btn.pack(side=tk.LEFT, padx=5)
        
        # Calculate button
        calc_btn = tk.Button(self.main_frame, text="🧮 CALCULATE",
                           font=('Segoe UI', 14, 'bold'),
                           bg=c['accent'], fg=c['text_light'],
                           relief=tk.RAISED, bd=3,
                           padx=40, pady=12,
                           command=self.calculate)
        calc_btn.pack(pady=20)
        
        # Result section
        self.result_frame = tk.LabelFrame(self.main_frame, text=" Result ",
                                          font=('Segoe UI', 13, 'bold'),
                                          bg=c['card'], fg=c['primary'],
                                          relief=tk.SOLID, bd=2)
        self.result_frame.pack(fill=tk.X, pady=15)
        
        inner_result = tk.Frame(self.result_frame, bg=c['card'])
        inner_result.pack(padx=20, pady=15, fill=tk.X)
        
        self.result_label = tk.Label(inner_result, text="Result:",
                                   font=('Segoe UI', 11),
                                   bg=c['card'], fg=c['text'])
        self.result_label.pack(anchor='w')
        
        self.result_display = tk.Label(inner_result,
                                     textvariable=self.current_result,
                                     font=('Segoe UI', 28, 'bold'),
                                     bg=c['card'], fg=c['accent'],
                                     anchor='center')
        self.result_display.pack(fill=tk.X, pady=10)
        
        # History section
        self.history_frame = tk.LabelFrame(self.main_frame, text=" Operation History ",
                                         font=('Segoe UI', 13, 'bold'),
                                         bg=c['card'], fg=c['primary'],
                                         relief=tk.SOLID, bd=2)
        self.history_frame.pack(fill=tk.BOTH, expand=True, pady=15)
        
        inner_history = tk.Frame(self.history_frame, bg=c['card'])
        inner_history.pack(padx=20, pady=15, fill=tk.BOTH, expand=True)
        
        self.history_label = tk.Label(inner_history, text="History:",
                                    font=('Segoe UI', 11),
                                    bg=c['card'], fg=c['text'])
        self.history_label.pack(anchor='w')
        
        self.history_text = tk.Text(inner_history,
                                  font=('Consolas', 10),
                                  height=6,
                                  bg=c['display_bg'], fg=c['text'],
                                  relief=tk.SOLID, bd=1)
        self.history_text.pack(fill=tk.BOTH, expand=True, pady=10)
        self.history_text.config(state=tk.DISABLED)
        
        # Control buttons
        control_frame = tk.Frame(self.main_frame, bg=c['bg'])
        control_frame.pack(fill=tk.X, pady=10)
        
        tk.Button(control_frame, text="🗑️ Clear All",
                font=('Segoe UI', 11, 'bold'),
                bg=c['accent'], fg=c['text_light'],
                relief=tk.RAISED, bd=2,
                padx=20, pady=8,
                command=self.clear).pack(side=tk.LEFT, padx=5)
        
        tk.Button(control_frame, text="📚 Help",
                font=('Segoe UI', 11, 'bold'),
                bg=c['secondary'], fg=c['text_light'],
                relief=tk.RAISED, bd=2,
                padx=20, pady=8,
                command=self.show_help).pack(side=tk.LEFT, padx=5)
        
        tk.Button(control_frame, text="ℹ️ About",
                font=('Segoe UI', 11, 'bold'),
                bg=c['primary'], fg=c['text_light'],
                relief=tk.RAISED, bd=2,
                padx=20, pady=8,
                command=self.show_about).pack(side=tk.LEFT, padx=5)
        
        tk.Button(control_frame, text="❌ Exit",
                font=('Segoe UI', 11, 'bold'),
                bg=c['accent'], fg=c['text_light'],
                relief=tk.RAISED, bd=2,
                padx=20, pady=8,
                command=self.exit_app).pack(side=tk.LEFT, padx=5)
    
    def add_operator(self, op):
        """Add operator to input and move cursor"""
        current = self.input_text.get()
        if current and not current.endswith(' '):
            current += ' '
        self.input_text.set(current + op + ' ')
        self.input_entry.focus()
        # Move cursor to end
        self.input_entry.icursor(tk.END)
    
    def add_operator_and_focus(self, op):
        """Add operator to input and move cursor"""
        self.add_operator(op)
    
    def calculate(self):
        """Calculate the expression"""
        expr = self.input_text.get().strip()
        if not expr:
            return
        
        try:
            result = self.evaluate(expr)
            self.current_result.set(str(result))
            self.add_to_history(f"{expr} = {result}")
            self.input_text.set("")
            self.input_entry.focus()
        except Exception as e:
            messagebox.showerror("Error", f"Invalid expression: {e}")
    
    def evaluate(self, expr):
        expr = expr.replace(' ', '')
        
        if expr.startswith('~'):
            return ~int(expr[1:])