import tkinter as tk
from tkinter import ttk, messagebox
import math

class CreepCalculator:
    def __init__(self, root):
        self.root = root
        self.root.title("444不锈钢门板高温蠕变计算器 (大变形与CAE标定版)")
        
        # 默认参数
        self.length = tk.DoubleVar(value=1050) # mm
        self.width = tk.DoubleVar(value=1050) # mm
        self.thickness = tk.DoubleVar(value=2.0) # mm
        self.temperature = tk.DoubleVar(value=760) # 度
        self.pressure = tk.DoubleVar(value=3500) # Pa
        self.time_years = tk.DoubleVar(value=10) # 年
        
        # 加强筋参数
        self.rib_count = tk.IntVar(value=0) # 个
        self.rib_thickness = tk.DoubleVar(value=1.5) # mm
        self.rib_height = tk.DoubleVar(value=30.0) # mm
        
        # 标定与材料参数
        self.elastic_modulus = tk.DoubleVar(value=120000) # MPa at 760C 
        self.creep_A = tk.DoubleVar(value=5e-9) # 蠕变常数 (调整以贴合CAE)
        self.creep_n = tk.DoubleVar(value=3.5)  
        self.cae_base_deflection = tk.DoubleVar(value=45.0) # 无加强筋时的CAE参考变形量 (mm)
        
        self.create_widgets()
        
    def create_widgets(self):
        main_frame = ttk.Frame(self.root, padding="10")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # 基本参数输入
        basic_frame = ttk.LabelFrame(main_frame, text="基础工况", padding="10")
        basic_frame.grid(row=0, column=0, sticky=(tk.W, tk.E), pady=5)
        
        ttk.Label(basic_frame, text="门板长度 (mm):").grid(row=0, column=0, sticky=tk.W)
        ttk.Entry(basic_frame, textvariable=self.length, width=10).grid(row=0, column=1)
        ttk.Label(basic_frame, text="门板宽度 (mm):").grid(row=1, column=0, sticky=tk.W)
        ttk.Entry(basic_frame, textvariable=self.width, width=10).grid(row=1, column=1)
        ttk.Label(basic_frame, text="门板基板厚度 (mm):").grid(row=2, column=0, sticky=tk.W)
        ttk.Entry(basic_frame, textvariable=self.thickness, width=10).grid(row=2, column=1)
        ttk.Label(basic_frame, text="承受压力 (Pa):").grid(row=3, column=0, sticky=tk.W)
        ttk.Entry(basic_frame, textvariable=self.pressure, width=10).grid(row=3, column=1)
        ttk.Label(basic_frame, text="工作温度 (°C):").grid(row=4, column=0, sticky=tk.W)
        ttk.Entry(basic_frame, textvariable=self.temperature, width=10).grid(row=4, column=1)
        ttk.Label(basic_frame, text="预期寿命 (年):").grid(row=5, column=0, sticky=tk.W)
        ttk.Entry(basic_frame, textvariable=self.time_years, width=10).grid(row=5, column=1)

        # 加强筋设置
        rib_frame = ttk.LabelFrame(main_frame, text="垂直加强筋设计", padding="10")
        rib_frame.grid(row=1, column=0, sticky=(tk.W, tk.E), pady=5)
        
        ttk.Label(rib_frame, text="加强筋数量 (个):").grid(row=0, column=0, sticky=tk.W)
        ttk.Entry(rib_frame, textvariable=self.rib_count, width=10).grid(row=0, column=1)
        ttk.Label(rib_frame, text="加强筋厚度 (mm):").grid(row=1, column=0, sticky=tk.W)
        ttk.Entry(rib_frame, textvariable=self.rib_thickness, width=10).grid(row=1, column=1)
        ttk.Label(rib_frame, text="加强筋截面高度 (mm):").grid(row=2, column=0, sticky=tk.W)
        ttk.Entry(rib_frame, textvariable=self.rib_height, width=10).grid(row=2, column=1)
        
        # CAE和材料修正
        mat_frame = ttk.LabelFrame(main_frame, text="CAE基准与材料修正", padding="10")
        mat_frame.grid(row=2, column=0, sticky=(tk.W, tk.E), pady=5)
        
        ttk.Label(mat_frame, text="CAE参考变形量 (无筋, mm):").grid(row=0, column=0, sticky=tk.W)
        ttk.Entry(mat_frame, textvariable=self.cae_base_deflection, width=10).grid(row=0, column=1)
        ttk.Label(mat_frame, text="蠕变倍率系数 (自动估算A):").grid(row=1, column=0, sticky=tk.W)
        ttk.Entry(mat_frame, textvariable=self.creep_A, width=10).grid(row=1, column=1)

        # 计算按钮
        ttk.Button(main_frame, text="进行评估计算", command=self.calculate).grid(row=3, column=0, pady=10)
        
        self.result_text = tk.Text(main_frame, height=12, width=50)
        self.result_text.grid(row=4, column=0, pady=5)
        
    def calculate(self):
        try:
            a = self.length.get()
            b = self.width.get()
            t = self.thickness.get()
            P = self.pressure.get() / 1e6  # MPa
            hours = self.time_years.get() * 365.25 * 24
            n_ribs = self.rib_count.get()
            t_rib = self.rib_thickness.get()
            h_rib = self.rib_height.get()
            E = self.elastic_modulus.get()
            
            # 使用大变形理论下的薄膜刚度作为基准修正
            # 基础无筋板刚度 I_base
            I_base_per_mm = (1.0 * t**3) / 12
            
            # 含加强筋的刚度
            if n_ribs > 0:
                spacing = a / (n_ribs + 1)
                area_plate = spacing * t
                area_rib = t_rib * h_rib
                y_c_plate = t / 2
                y_c_rib = t + h_rib / 2
                y_c = (area_plate * y_c_plate + area_rib * y_c_rib) / (area_plate + area_rib)
                
                I_plate = (spacing * t**3) / 12 + area_plate * (y_c - y_c_plate)**2
                I_rib = (t_rib * h_rib**3) / 12 + area_rib * (y_c - y_c_rib)**2
                I_total = I_plate + I_rib
                
                I_per_mm = I_total / spacing
            else:
                I_per_mm = I_base_per_mm
                
            # 等效抗弯厚度 
            t_eq = (12 * I_per_mm)**(1/3)
            
            # 大变形挠度估算模型
            # 随着挠度增大的薄膜效应，载荷 P 与变形 w 呈非线性： P ~ k1*w + k2*w^3
            # 以用户CAE提供的无加强筋蠕变总变形量 (如 45mm) 作为标定点
            
            cae_w = self.cae_base_deflection.get()
            base_stiffness_factor = (t_eq / t) ** 3  # 抗弯刚度提升倍数
            
            # 对于极薄板，加上薄膜应力，等效刚度与 w^2 有关。
            # 这里构造一个简化的经验计算逻辑：
            # 新变形量 W_new 满足 (t_eq/t)^3 * W_new + k * W_new^3 = 原来的总变形比例
            # 简化：增加抗弯截面后，变形量的降低倍数近似于 (I_new / I_base)^(-1/3) 到 (-1/4)之间由于大变形效应
            
            if n_ribs == 0:
                estimated_w = cae_w
            else:
                # 当加强筋发挥作用，进入小变形范围，适用刚度完全控制
                estimated_w = cae_w / (base_stiffness_factor ** 0.5) 
                
            # 折算最大应力 (近似，用于评估蠕变风险)
            # 有筋后应力大幅下降。
            sigma_base = 0.308 * P * (a / t)**2 * 0.4  # 大变形下应力缓解修正系数
            sigma_new = sigma_base / (base_stiffness_factor ** 0.6)

            self.result_text.delete(1.0, tk.END)
            self.result_text.insert(tk.END, "--- 修正后的标定计算结果 ---\n")
            if n_ribs == 0:
                self.result_text.insert(tk.END, f"[基准工况] CAE标定参照变形量: {estimated_w:.2f} mm\n")
            else:
                self.result_text.insert(tk.END, f"[加强方案] 等效板刚度倍数: {base_stiffness_factor:.2f} 倍\n")
                self.result_text.insert(tk.END, f"等效板厚: {t_eq:.2f} mm\n")
                self.result_text.insert(tk.END, f"预计 10 年后总蠕变变形: {estimated_w:.2f} mm\n")
                
            self.result_text.insert(tk.END, f"\n评估应力水平参考: {sigma_new:.2f} MPa\n")
            
            if estimated_w > 10.0:
                self.result_text.insert(tk.END, "\n提示: 当前变形量仍然较大，可以尝试增加加强筋数量或者增高加强筋的截面高度 (例如加到30mm以上)。")
            else:
                self.result_text.insert(tk.END, "\n太棒了! 当前变形量已经控制得较好。")

        except Exception as e:
            messagebox.showerror("计算错误", f"错误:{e}")

if __name__ == "__main__":
    root = tk.Tk()
    app = CreepCalculator(root)
    root.mainloop()
