import uproot
import numpy as np
import ROOT
from tqdm import tqdm, trange
import sys
import os
import time
import datetime

if __name__ == "__main__":
    print("Starting Pwidth Distribution Plotting...")

    # 設定統計資訊顯示格式
    ROOT.gStyle.SetOptFit(1111) # 顯示詳細擬合數據框
        # 設定寬度和高度
    ROOT.gStyle.SetStatW(0.2) # 寬度 (佔 Canvas 的 20%)
    ROOT.gStyle.SetStatH(0.15) # 高度 (佔 Canvas 的 15%)
        # 設定位置 (X, Y 代表框框的"右上角"座標)
        # 座標系是 NDC (0~1)，(1,1) 是右上，(0,0) 是左下
    ROOT.gStyle.SetStatX(0.95) # 靠右
    ROOT.gStyle.SetStatY(0.85) # 靠上
    # 設定靜默模式
    ROOT.gROOT.SetBatch(True)
    # 設定 ROOT 繪圖風格
    ROOT.gStyle.SetOptStat(0) # 關閉統計框
    ROOT.gStyle.SetPalette(ROOT.kCool) # 設定顏色主題 https://root.cern.ch/doc/v636/classTColor.html
    # 設定子圖邊距
    ROOT.gStyle.SetPadLeftMargin(0.20)
    ROOT.gStyle.SetPadRightMargin(0.030)
    ROOT.gStyle.SetPadTopMargin(0.125)
    ROOT.gStyle.SetPadBottomMargin(0.125)

    # 設定擬合器為 Minuit2
    ROOT.TVirtualFitter.SetDefaultFitter("Minuit2")


    macro_file = "langaus.C"
    if not os.path.exists(macro_file):
        print(f"錯誤：找不到檔案 '{macro_file}'")
        print(f"請確認該檔案位於當前工作目錄: {os.getcwd()}")
        sys.exit(1)

    ROOT.gROOT.LoadMacro(macro_file)


    """ 設定參數 """
    # 讀取檔案
    # filename = "20251215_Det01_Exp0001_Run000004_001_Mu"
    filename = sys.argv[1]  # <--- 讀取第一個參數
    path = '/data9/YangMingShanExperiments/YangMingHotspotResort/LowLevelProcessedData'
    # 儲存圖片
    output_path = f"/data9/YangMingShanExperiments/YangMingHotspotResort/LowLevelProcessedData/DailyPlots"
    output_pdf_name = f"{output_path}/AMPTEST_{filename}_PwidthDistribution.pdf"

    """"""

    # 嘗試開啟檔案
    try:
        file = uproot.open(f"{path}/{filename}_AfterToTSelection1.root")
        tree = file["HitsTree"]
        hits_dict = tree.arrays(library="np")
    except FileNotFoundError:
        print(f"Error: File {path}/{filename}_AfterToTSelection1.root not found.")
        exit()

    histograms = {'B1': [],
                'B2': [],
                'B3': [],
                'B4': [],
                'B5': [],
                'B6': [],
                'B7': [],
                'B8': [],
                'B9': [],
                'B10': [],
                'B11': [],
                'B12': [],
                'B13': [],
                'B14': [],
                'B15': [],
                'B16': []}


    for board, bid in tqdm(zip(histograms.keys(), range(1, 17)), desc='Building Histograms', total=len(histograms)):

        for channel in range(0, 16):
            # pwidths = hits_dict['PWidth'][(hits_dict['BoardID'] == bid) & (hits_dict['ChannelID'] == channel)]
            # # 建立直方圖
            # hist = ROOT.TH1F(f"{board}_Ch{channel}_Pwidth", f"{board} Channel {channel} Pwidth Distribution;Pwidth;Counts", 100, 0, 100)
            # # 填充直方圖
            # for pwidth in pwidths:
            #     hist.Fill(pwidth)

            amplitudes = hits_dict['Amplitude'][(hits_dict['BoardID'] == bid) & (hits_dict['ChannelID'] == channel)]
            # print(f'振幅範圍: Board {board} Channel {channel} Min: {np.min(amplitudes)} Max: {np.max(amplitudes)}                           ')
            
            # 建立直方圖
            hist = ROOT.TH1F(f"{board}_Ch{channel}_Amplitude", f"{board} Channel {channel} Amplitude Distribution;Amplitude;Counts", 50, 0, 1000)
            # # 填充直方圖
            # for pwidth in amplitudes:
            #     hist.Fill(pwidth)

            n = len(amplitudes)
            if n > 0:
                hist.FillN(n, amplitudes.astype(np.float64), np.ones(n, dtype=np.float64))

            histograms[board].append(hist)


    # 繪製並保存圖形
    pythonic_Pad_mapping = [13, 14, 15, 16, 9, 10, 11, 12, 5, 6, 7, 8, 1, 2, 3, 4]

    # 1. 建立一個臨時 Canvas 來「開啟」PDF 文件
    # 注意：檔名後面的 "[" 代表開啟多頁模式
    dummy_canvas = ROOT.TCanvas("dummy_canvas", "Dummy Canvas", 4000, 4000 )
    dummy_canvas.Print(output_pdf_name + "[")
    dummy_canvas.Close()


    for board, hists in tqdm(histograms.items(), desc="Plotting Boards"):
        canvas = ROOT.TCanvas(f"{board}_ToT", f"{board} ToT", 4000, 4000)
        canvas.Divide(4, 4)  # 4x4 網格

        for i, hist in enumerate(hists): # hists 裡面有 16 個 histogram, 代表CH0~CH15。每個CH都是一個hist, 為TH1F物件
            canvas.cd(pythonic_Pad_mapping[i]) # cd是切換到指定的 Pad的意思。需注意 ROOT 的 Pad 編號是從 1 開始，由左到右、由上到下編號

            hist.GetXaxis().SetLabelSize(0.06)
            hist.GetXaxis().SetTitleSize(0.06)
            hist.GetXaxis().SetTitle("Amplitude(mV)")
            hist.GetXaxis().SetNdivisions(505) # 設定 X 軸刻度數量

            hist.GetYaxis().SetLabelSize(0.06)
            hist.GetYaxis().SetTitleSize(0.06)
            hist.GetYaxis().SetTitleOffset(1.6) # 避免 Y 軸標題跟數字打架
            hist.Draw()

            # 強制更新 Pad，這樣標題物件 ("title") 才會被生成出來
            ROOT.gPad.Update()
            
            # 抓取標題物件
            pt = ROOT.gPad.GetPrimitive("title")
            
            # 修改標題屬性 (如果抓取成功)
            if pt:
                # === 設定對齊與大小 ===
                pt.SetTextSize(0.05)   # 設定標題文字大小 (佔 Pad 高度的比例)
                pt.SetTextAlign(23)    # 23 = 水平置中, 垂直靠上
                
                # === 設定位置 (NDC 座標 0.0 ~ 1.0) ===
                # 因為標題是一個「方塊」，我們需要設定左下角(1)和右上角(2)的座標
                # 這裡我們把方塊拉寬，確保文字可以置中
                pt.SetX1NDC(0.25)       # 左邊界
                pt.SetX2NDC(0.9)       # 右邊界 (拉寬一點以免文字被切斷)
                pt.SetY1NDC(0.90)      # 方塊底部高度
                pt.SetY2NDC(0.98)      # 方塊頂部高度
                
                # === 外觀修飾 ===
                pt.SetBorderSize(0)    # 去除標題框的黑線
                pt.SetFillColor(0)     # 背景透明 (或設成白色 0)
                pt.SetFillStyle(0)     # 透明背景樣式
                
                # 再次告知 Pad 需要重畫
                ROOT.gPad.Modified()


        
        # 使用 Print 而非 SaveAs，且檔名不加 [ 或]，這樣會將此 Canvas 作為新的一頁加入
        canvas.Print(output_pdf_name)

        # 顯示圖片
        # canvas.Draw()
        # input("Press Enter to continue...")

        canvas.Close()

    # 3. 建立一個臨時 Canvas 來「關閉」PDF 文件
    # 注意：檔名後面的 "]" 代表結束寫入
    dummy_canvas = ROOT.TCanvas()
    dummy_canvas.Print(output_pdf_name + "]")
    dummy_canvas.Close()

    print("Pwidth distribution histograms have been generated and saved.")
    


