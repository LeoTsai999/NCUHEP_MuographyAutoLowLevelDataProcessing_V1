import numpy as np
import pandas as pd
# from tqdm import trange, tqdm
from array import array
import uproot
import json
import awkward as ak
import sys

def EventsToSheetLikeDict(events):

    keys = events[0].keys() # 用第一個event來抓key(反正大家都一樣)

    local_sheet_like_dict = {key: [] for key in keys} # 創一個字典, 每個key對應一個空list
    
    for event in events:
        for key in keys:
            if key in event:
                local_sheet_like_dict[key].extend(event[key])

    return local_sheet_like_dict

def SheetLikeDictToEvents(sheet_like_dict):
    # sheet_like_dict: 每個key對應一個list, list中包含所有事件的hits資訊
    local_events = []
    unique_ids, start_indices, counts = np.unique(sheet_like_dict["EventID"], return_index=True, return_counts=True)
    for start, count in zip(start_indices, counts):
        event = {key: sheet_like_dict[key][start:start+count] for key in sheet_like_dict.keys()}
        local_events.append(event)
    return local_events

def NotSingleHitSelection(events):
    # 移除只有一個hit的event。
    events = np.array(events)
    print('\nRemove single hit events')
    mask = np.ones(len(events), dtype=bool)
    for i in range(len(events)):

        if len(events[i]["EventID"]) == 1:
            mask[i] = False
        else:
            mask[i] = True
    NotSingleHitEvents = events[mask]
    print
    print(f'通過 NotSingleHitSelection 的事件數量： {len(NotSingleHitEvents)}, 通過率{100*(len(NotSingleHitEvents)/len(events)):.5f}%')
    del events
    return NotSingleHitEvents

def NotShowerSelection(events):
     # events為一list。每個元素為一字典，包含一個event的所有hits資訊。
    events = np.array(events)
    
    NotShowerEvents_ = []

    for event in events: # event：字典，包含hits的資訊
        if len(event['BoardID']) <= 8:                     # 因為一個event中，不管哪個鍵的值數量都會一樣，故選哪個屬性來做計數沒差，隨便選一個就好
            NotShowerEvents_.append(event)
    
    NotShowerEvents = []
    for event in NotShowerEvents_:
        L1_mask = event['LayerID'] == 1
        L2_mask = event['LayerID'] == 2
        L3_mask = event['LayerID'] == 3
        L4_mask = event['LayerID'] == 4

        L1_hits = event['BoardID'][L1_mask]
        L2_hits = event['BoardID'][L2_mask]
        L3_hits = event['BoardID'][L3_mask]
        L4_hits = event['BoardID'][L4_mask]

        if len(L1_hits) <= 3 and len(L2_hits) <= 3 and len(L3_hits) <= 3 and len(L4_hits) <= 2:
            NotShowerEvents.append(event)
    
    print(f'通過 NotShowerSelection 的事件數量： {len(NotShowerEvents)}, 通過率{100*(len(NotShowerEvents)/len(events)):.5f}%')
    del events
    return NotShowerEvents
        
def FourLayerHitSelection(events):
    # 只接受有4層板皆被觸發的事件
    events = np.array(events)
    FourLayerHitEvents = []
    for i in range(len(events)):
        event = events[i]
        if len(np.unique(event['LayerID'])) == 4:
            FourLayerHitEvents.append(event)

    print(f'通過 FourLayerHitSelection 的事件數量： {len(FourLayerHitEvents)}, 通過率{100*(len(FourLayerHitEvents)/len(events)):.5f}%')
    del events
    return FourLayerHitEvents

def ToTSelection_ver1(events):
    events = np.array(events)

    NotShowerEvents_ = []

    for event in events: 
        if len(event['BoardID']) <= 8:        # 因為一個event中，不管哪個鍵的值數量都會一樣，故選哪個屬性來做計數沒差，隨便選一個就好
            NotShowerEvents_.append(event)

    NotShowerEvents = []
    for event in NotShowerEvents_:
        L1_mask = event['LayerID'] == 1
        L2_mask = event['LayerID'] == 2
        L3_mask = event['LayerID'] == 3
        L4_mask = event['LayerID'] == 4

        L1_hits = event['BoardID'][L1_mask]
        L2_hits = event['BoardID'][L2_mask]
        L3_hits = event['BoardID'][L3_mask]
        L4_hits = event['BoardID'][L4_mask]

        if len(L1_hits) <= 3 and len(L2_hits) <= 3 and len(L3_hits) <= 3 and len(L4_hits) <= 3:
            NotShowerEvents.append(event)

    ToTEvents = []
    for event in NotShowerEvents:

        statement1 = 1 in event['LayerID'] and 2 in event['LayerID']  # B1和B2都有被觸發
        statement2 = 2 in event['LayerID'] and 3 in event['LayerID']  # B2和B3都有被觸發
        statement3 = 3 in event['LayerID'] and 4 in event['LayerID']  # B3和B4都有被觸發

        if statement1 or statement2 or statement3:
            ToTEvents.append(event)


    print(f'通過 ToTSelection 1 的事件數量： {len(ToTEvents)}, 通過率{100*(len(ToTEvents)/len(events)):.5f}%')
    del events
    return ToTEvents

def ToTSelection_ver2(events):
    events = np.array(events)

    NotShowerEvents_ = []

    for event in events: 
        if len(event['BoardID']) <= 8:        # 因為一個event中，不管哪個鍵的值數量都會一樣，故選哪個屬性來做計數沒差，隨便選一個就好
            NotShowerEvents_.append(event)

    NotShowerEvents = []
    for event in NotShowerEvents_:
        L1_mask = event['LayerID'] == 1
        L2_mask = event['LayerID'] == 2
        L3_mask = event['LayerID'] == 3
        L4_mask = event['LayerID'] == 4

        L1_hits = event['BoardID'][L1_mask]
        L2_hits = event['BoardID'][L2_mask]
        L3_hits = event['BoardID'][L3_mask]
        L4_hits = event['BoardID'][L4_mask]

        if len(L1_hits) <= 3 and len(L2_hits) <= 3 and len(L3_hits) <= 3 and len(L4_hits) <= 3:
            NotShowerEvents.append(event)

    ToTEvents = []
    for event in NotShowerEvents:

        statement1 = 1 in event['LayerID'] and 2 in event['LayerID'] and 3 in event['LayerID']  # B1和B2和B3都有被觸發
        statement2 = 2 in event['LayerID'] and 3 in event['LayerID'] and 4 in event['LayerID']  # B2和B3和B4都有被觸發

        if statement1 or statement2:
            ToTEvents.append(event)


    print(f'通過 ToTSelection 2 的事件數量： {len(ToTEvents)}, 通過率{100*(len(ToTEvents)/len(events)):.5f}%')
    del events
    return ToTEvents



"""
輸入參數
"""

path        = '/data9/YangMingShanExperiments/YangMingHotspotResort/LowLevelProcessedData/'  # 001_HitsProcessing處理後的ROOT檔案儲存路徑
output_path = '/data9/YangMingShanExperiments/YangMingHotspotResort/LowLevelProcessedData/'  # 這個檔案處理後的ROOT檔案儲存路徑

# 檢查是否有輸入參數
if len(sys.argv) < 2:
    print("錯誤: 請輸入檔案名稱")
    sys.exit(1)

file_name = sys.argv[1]  # <--- 讀取第一個參數

if __name__ == "__main__":

    file = uproot.open(f"{path}{file_name}_Processed.root")  # 1. 開啟 ROOT 檔案
    tree = file["HitsTree"]                          # 取得 TTree 物件

# 2. 把 TTree 轉成字典，每個 key 對應一個 numpy 陣列
    hits_dict = tree.arrays(library="np")

    # 3. 把字典轉成以事件為單位的列表
    print('--> Converting Sheet-Like Dict to Events...')
    events = SheetLikeDictToEvents(hits_dict)

    print('--> ToT Selection1 ...')
    ToTEvents_1 = ToTSelection_ver1(events)
    with uproot.recreate(f"{output_path}{file_name}_AfterToTSelection1.root") as file:
        file.mktree("HitsTree", EventsToSheetLikeDict(ToTEvents_1))  # 建立一個新的 TTree，名稱為 "HitsTree" 並寫入資料

    del ToTEvents_1  # 釋放記憶體
    
    # print('--> ToT Selection2 ...')
    # ToTEvents_2 = ToTSelection_ver2(events)
    # with uproot.recreate(f"{output_path}{file_name}_AfterToTSelection2.root") as file:
    #     file.mktree("HitsTree", EventsToSheetLikeDict(ToTEvents_2))  # 建立一個新的 TTree，名稱為 "HitsTree" 並寫入資料

    # del ToTEvents_2  # 釋放記憶體

    print('--> Not Single Hit Selection...')
    events = NotSingleHitSelection(events) # 跟FourLayerHitSelection有重複效果，但後面兩個執行速度較長快，故先執行這個以減少事件數量
    print('--> Not Shower Selection...')
    events = NotShowerSelection(events)
    print('--> Four Layer Hit Selection...')
    events = FourLayerHitSelection(events)
    
    print(f'最終通過事件數量： {len(events)}')  

    with uproot.recreate(f"{output_path}{file_name}_AfterSelection.root") as file:
        file.mktree("HitsTree", EventsToSheetLikeDict(events)) # 建立一個新的 TTree，名稱為 "HitsTree" 並寫入資料

