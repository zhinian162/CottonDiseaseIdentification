KNOWLEDGE_GRAPH_DATA = {
    "nodes": [
        {
            "id": "cotton",
            "name": "棉花",
            "category": "center",
            "description": "棉花（Gossypium spp.）是锦葵科棉属植物，是全球重要的经济作物，主要用于纺织工业。",
            "icon": "🌿"
        },
        # 五种病害节点
        {
            "id": "blight",
            "name": "枯萎病",
            "category": "disease",
            "description": "棉花枯萎病是由镰刀菌引起的土传病害，主要危害维管束系统，导致植株枯萎死亡。",
            "icon": "🍂"
        },
        {
            "id": "curl",
            "name": "卷叶病",
            "category": "disease",
            "description": "棉花卷叶病主要由病毒引起，通过蚜虫等媒介传播，导致叶片卷曲变形，影响光合作用。",
            "icon": "🍃"
        },
        {
            "id": "grey_mildew",
            "name": "灰霉病",
            "category": "disease",
            "description": "棉花灰霉病是由灰葡萄孢菌引起的真菌性病害，在高湿环境下易发，叶片表面出现灰色霉层。",
            "icon": "🌫️"
        },
        {
            "id": "leaf_spot",
            "name": "叶斑病",
            "category": "disease",
            "description": "棉花叶斑病主要由链格孢菌引起，叶片出现不规则斑点，严重影响光合作用和产量。",
            "icon": "⚫"
        },
        {
            "id": "wilt",
            "name": "青枯病",
            "category": "disease",
            "description": "棉花青枯病是由青枯病菌引起的维管束病害，发病急骤，植株迅速青枯死亡。",
            "icon": "💀"
        },
        # 症状节点 - 枯萎病
        {
            "id": "blight_symptom_1",
            "name": "叶片萎蔫",
            "category": "symptom",
            "description": "叶片从下向上逐渐萎蔫，初期表现为叶片边缘发黄",
            "parent": "blight"
        },
        {
            "id": "blight_symptom_2",
            "name": "维管束褐变",
            "category": "symptom",
            "description": "茎秆维管束变褐色，横切面可见明显的褐色环纹",
            "parent": "blight"
        },
        {
            "id": "blight_symptom_3",
            "name": "植株矮化",
            "category": "symptom",
            "description": "病株生长缓慢，植株矮小，节间缩短",
            "parent": "blight"
        },
        # 症状节点 - 卷叶病
        {
            "id": "curl_symptom_1",
            "name": "叶片卷曲",
            "category": "symptom",
            "description": "叶片向上或向下卷曲，严重时呈筒状",
            "parent": "curl"
        },
        {
            "id": "curl_symptom_2",
            "name": "叶片增厚",
            "category": "symptom",
            "description": "叶片变厚变脆，叶色深绿",
            "parent": "curl"
        },
        {
            "id": "curl_symptom_3",
            "name": "蚜虫传播",
            "category": "symptom",
            "description": "主要由蚜虫等刺吸式口器害虫传播病毒",
            "parent": "curl"
        },
        # 症状节点 - 灰霉病
        {
            "id": "grey_mildew_symptom_1",
            "name": "灰色霉层",
            "category": "symptom",
            "description": "叶片、花蕾表面出现灰色霉状物，湿度大时尤为明显",
            "parent": "grey_mildew"
        },
        {
            "id": "grey_mildew_symptom_2",
            "name": "水渍状病斑",
            "category": "symptom",
            "description": "初期出现水渍状不规则病斑，后扩大为褐色",
            "parent": "grey_mildew"
        },
        {
            "id": "grey_mildew_symptom_3",
            "name": "高湿易发",
            "category": "symptom",
            "description": "在相对湿度85%以上、温度20-25℃时易发病",
            "parent": "grey_mildew"
        },
        # 症状节点 - 叶斑病
        {
            "id": "leaf_spot_symptom_1",
            "name": "圆形病斑",
            "category": "symptom",
            "description": "叶片出现圆形或不规则形病斑，边缘褐色，中央灰白色",
            "parent": "leaf_spot"
        },
        {
            "id": "leaf_spot_symptom_2",
            "name": "病斑穿孔",
            "category": "symptom",
            "description": "后期病斑中央破裂穿孔，影响叶片功能",
            "parent": "leaf_spot"
        },
        {
            "id": "leaf_spot_symptom_3",
            "name": "落叶严重",
            "category": "symptom",
            "description": "严重时叶片大量脱落，影响棉花产量和品质",
            "parent": "leaf_spot"
        },
        # 症状节点 - 青枯病
        {
            "id": "wilt_symptom_1",
            "name": "急性萎蔫",
            "category": "symptom",
            "description": "植株突然萎蔫，叶片保持绿色但迅速枯死",
            "parent": "wilt"
        },
        {
            "id": "wilt_symptom_2",
            "name": "根部腐烂",
            "category": "symptom",
            "description": "根系变褐腐烂，皮层易剥落",
            "parent": "wilt"
        },
        {
            "id": "wilt_symptom_3",
            "name": "维管束变色",
            "category": "symptom",
            "description": "茎秆维管束变褐，横切面挤压有菌脓溢出",
            "parent": "wilt"
        },
        # 防治方法节点
        {
            "id": "treatment_chemical",
            "name": "化学防治",
            "category": "treatment",
            "description": "使用杀菌剂、杀虫剂等化学药剂进行防治",
            "icon": "💊"
        },
        {
            "id": "treatment_agricultural",
            "name": "农业防治",
            "category": "treatment",
            "description": "通过轮作、选种、田间管理等农业措施防治病害",
            "icon": "🌾"
        },
        {
            "id": "treatment_biological",
            "name": "生物防治",
            "category": "treatment",
            "description": "利用天敌、微生物等生物手段防治病害",
            "icon": "🦠"
        },
        # 具体防治措施
        {
            "id": "treat_blight_1",
            "name": "恶霉灵灌根",
            "category": "treatment_detail",
            "description": "发病初期使用恶霉灵进行灌根处理，可有效控制病害蔓延",
            "parent": "blight"
        },
        {
            "id": "treat_blight_2",
            "name": "轮作倒茬",
            "category": "treatment_detail",
            "description": "与非寄主作物轮作3-5年，减少土壤中病原菌数量",
            "parent": "blight"
        },
        {
            "id": "treat_curl_1",
            "name": "防治蚜虫",
            "category": "treatment_detail",
            "description": "使用吡虫啉、啶虫脒等药剂防治蚜虫，切断病毒传播途径",
            "parent": "curl"
        },
        {
            "id": "treat_curl_2",
            "name": "清除病株",
            "category": "treatment_detail",
            "description": "及时拔除病株并销毁，减少毒源",
            "parent": "curl"
        },
        {
            "id": "treat_grey_1",
            "name": "嘧霉胺喷洒",
            "category": "treatment_detail",
            "description": "使用嘧霉胺、异菌脲等杀菌剂喷洒，控制灰霉病蔓延",
            "parent": "grey_mildew"
        },
        {
            "id": "treat_grey_2",
            "name": "加强通风",
            "category": "treatment_detail",
            "description": "合理密植，加强田间通风，降低湿度",
            "parent": "grey_mildew"
        },
        {
            "id": "treat_spot_1",
            "name": "多菌灵喷洒",
            "category": "treatment_detail",
            "description": "使用多菌灵、代森锰锌等杀菌剂喷洒，防治叶斑病",
            "parent": "leaf_spot"
        },
        {
            "id": "treat_spot_2",
            "name": "清理病叶",
            "category": "treatment_detail",
            "description": "及时清理病叶并销毁，减少病原菌传播",
            "parent": "leaf_spot"
        },
        {
            "id": "treat_wilt_1",
            "name": "链霉素灌根",
            "category": "treatment_detail",
            "description": "使用农用链霉素灌根，控制青枯病菌",
            "parent": "wilt"
        },
        {
            "id": "treat_wilt_2",
            "name": "避免积水",
            "category": "treatment_detail",
            "description": "合理灌溉，避免田间积水，减少病害发生",
            "parent": "wilt"
        },
        # 生物防治措施
        {
            "id": "treat_blight_bio",
            "name": "木霉菌制剂",
            "category": "treatment_detail",
            "description": "使用木霉菌生物制剂灌根，抑制枯萎病菌生长",
            "parent": "blight"
        },
        {
            "id": "treat_curl_bio",
            "name": "释放天敌",
            "category": "treatment_detail",
            "description": "释放瓢虫、草蛉等蚜虫天敌，减少病毒传播媒介",
            "parent": "curl"
        },
        {
            "id": "treat_grey_bio",
            "name": "枯草芽孢杆菌",
            "category": "treatment_detail",
            "description": "使用枯草芽孢杆菌制剂喷洒，抑制灰霉病菌",
            "parent": "grey_mildew"
        },
        {
            "id": "treat_spot_bio",
            "name": "多粘类芽孢杆菌",
            "category": "treatment_detail",
            "description": "使用多粘类芽孢杆菌制剂喷洒，防治叶斑病",
            "parent": "leaf_spot"
        },
        {
            "id": "treat_wilt_bio",
            "name": "荧光假单胞菌",
            "category": "treatment_detail",
            "description": "使用荧光假单胞菌制剂灌根，抑制青枯病菌",
            "parent": "wilt"
        }
    ],
    "links": [
        # 棉花到病害
        {"source": "cotton", "target": "blight", "name": "易感", "value": 1},
        {"source": "cotton", "target": "curl", "name": "易感", "value": 1},
        {"source": "cotton", "target": "grey_mildew", "name": "易感", "value": 1},
        {"source": "cotton", "target": "leaf_spot", "name": "易感", "value": 1},
        {"source": "cotton", "target": "wilt", "name": "易感", "value": 1},
        
        # 病害到症状
        {"source": "blight", "target": "blight_symptom_1", "name": "症状", "value": 2},
        {"source": "blight", "target": "blight_symptom_2", "name": "症状", "value": 2},
        {"source": "blight", "target": "blight_symptom_3", "name": "症状", "value": 2},
        
        {"source": "curl", "target": "curl_symptom_1", "name": "症状", "value": 2},
        {"source": "curl", "target": "curl_symptom_2", "name": "症状", "value": 2},
        {"source": "curl", "target": "curl_symptom_3", "name": "症状", "value": 2},
        
        {"source": "grey_mildew", "target": "grey_mildew_symptom_1", "name": "症状", "value": 2},
        {"source": "grey_mildew", "target": "grey_mildew_symptom_2", "name": "症状", "value": 2},
        {"source": "grey_mildew", "target": "grey_mildew_symptom_3", "name": "症状", "value": 2},
        
        {"source": "leaf_spot", "target": "leaf_spot_symptom_1", "name": "症状", "value": 2},
        {"source": "leaf_spot", "target": "leaf_spot_symptom_2", "name": "症状", "value": 2},
        {"source": "leaf_spot", "target": "leaf_spot_symptom_3", "name": "症状", "value": 2},
        
        {"source": "wilt", "target": "wilt_symptom_1", "name": "症状", "value": 2},
        {"source": "wilt", "target": "wilt_symptom_2", "name": "症状", "value": 2},
        {"source": "wilt", "target": "wilt_symptom_3", "name": "症状", "value": 2},
        
        # 病害到防治方法
        {"source": "blight", "target": "treat_blight_1", "name": "防治", "value": 3},
        {"source": "blight", "target": "treat_blight_2", "name": "防治", "value": 3},
        
        {"source": "curl", "target": "treat_curl_1", "name": "防治", "value": 3},
        {"source": "curl", "target": "treat_curl_2", "name": "防治", "value": 3},
        
        {"source": "grey_mildew", "target": "treat_grey_1", "name": "防治", "value": 3},
        {"source": "grey_mildew", "target": "treat_grey_2", "name": "防治", "value": 3},
        
        {"source": "leaf_spot", "target": "treat_spot_1", "name": "防治", "value": 3},
        {"source": "leaf_spot", "target": "treat_spot_2", "name": "防治", "value": 3},
        
        {"source": "wilt", "target": "treat_wilt_1", "name": "防治", "value": 3},
        {"source": "wilt", "target": "treat_wilt_2", "name": "防治", "value": 3},
        
        # 防治方法分类
        {"source": "treat_blight_1", "target": "treatment_chemical", "name": "属于", "value": 4},
        {"source": "treat_grey_1", "target": "treatment_chemical", "name": "属于", "value": 4},
        {"source": "treat_spot_1", "target": "treatment_chemical", "name": "属于", "value": 4},
        {"source": "treat_wilt_1", "target": "treatment_chemical", "name": "属于", "value": 4},
        {"source": "treat_curl_1", "target": "treatment_chemical", "name": "属于", "value": 4},
        
        {"source": "treat_blight_2", "target": "treatment_agricultural", "name": "属于", "value": 4},
        {"source": "treat_grey_2", "target": "treatment_agricultural", "name": "属于", "value": 4},
        {"source": "treat_spot_2", "target": "treatment_agricultural", "name": "属于", "value": 4},
        {"source": "treat_wilt_2", "target": "treatment_agricultural", "name": "属于", "value": 4},
        {"source": "treat_curl_2", "target": "treatment_agricultural", "name": "属于", "value": 4},
        
        # 病害到生物防治方法
        {"source": "blight", "target": "treat_blight_bio", "name": "防治", "value": 3},
        {"source": "curl", "target": "treat_curl_bio", "name": "防治", "value": 3},
        {"source": "grey_mildew", "target": "treat_grey_bio", "name": "防治", "value": 3},
        {"source": "leaf_spot", "target": "treat_spot_bio", "name": "防治", "value": 3},
        {"source": "wilt", "target": "treat_wilt_bio", "name": "防治", "value": 3},
        
        # 生物防治方法分类
        {"source": "treat_blight_bio", "target": "treatment_biological", "name": "属于", "value": 4},
        {"source": "treat_curl_bio", "target": "treatment_biological", "name": "属于", "value": 4},
        {"source": "treat_grey_bio", "target": "treatment_biological", "name": "属于", "value": 4},
        {"source": "treat_spot_bio", "target": "treatment_biological", "name": "属于", "value": 4},
        {"source": "treat_wilt_bio", "target": "treatment_biological", "name": "属于", "value": 4}
    ]
}
