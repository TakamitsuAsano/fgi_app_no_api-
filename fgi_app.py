import streamlit as st
import pandas as pd
import datetime

# --- ページ設定 ---
st.set_page_config(page_title="No-API FGI Prompt Generator", layout="wide")

st.title("📋 FGI Prompt Generator (No-API Ver.)")
st.caption("APIキー不要。GeminiやChatGPT用の「プロンプト」を作成するツールです。")

# --- サイドバー：設定 ---
with st.sidebar:
    st.header("🔧 設定エリア")
    
    topic = st.text_input("インタビューのテーマ", value="新しいコーヒーブランドのコンセプト受容性")
    target_duration = st.slider("想定インタビュー時間（分）", 30, 120, 60, step=10)
    
    st.subheader("🤖 モデレーター設定")
    moderator_style = st.selectbox("深掘りスタイル", ["バランス型", "共感重視（優しく）", "追求重視（シビアに）"])
    
    st.write("---")
    st.subheader("👥 参加者設定")
    
    # 参加者データ管理
    if "participants_list" not in st.session_state:
        st.session_state.participants_list = [
            {"name": "田中さん", "profile": "40歳既婚女性。年収800万。無駄な出費は嫌い。"},
            {"name": "佐藤さん", "profile": "28歳独身男性。年収500万。趣味には金を使うが効率重視。"}
        ]
    
    with st.expander("➕ 参加者を追加"):
        new_name = st.text_input("名前")
        new_prof = st.text_area("属性・ナラティブ")
        if st.button("追加"):
            if new_name and new_prof:
                st.session_state.participants_list.append({"name": new_name, "profile": new_prof})
                st.rerun()
    
    # 参加者一覧表示と削除
    if st.session_state.participants_list:
        st.write("登録済み参加者:")
        for i, p in enumerate(st.session_state.participants_list):
            col_a, col_b = st.columns([4, 1])
            col_a.text(f"{p['name']}")
            if col_b.button("×", key=f"del_{i}"):
                st.session_state.participants_list.pop(i)
                st.rerun()

# --- メインエリア：タブ構成 ---
tab1, tab2, tab3 = st.tabs(["1️⃣ シミュレーション用プロンプト作成", "2️⃣ 結果の入力と確認", "3️⃣ 分析用プロンプト作成"])

# ==========================================
# Tab 1: シミュレーションプロンプト生成
# ==========================================
with tab1:
    st.header("Step 1: 会話生成用プロンプト")
    st.markdown("以下の設定でプロンプトを生成します。これをコピーして**GeminiやChatGPT**に貼り付けてください。")
    
    # 刺激物設定
    with st.expander("📺 刺激物（コンセプトなど）を含める場合はこちら"):
        stimulus_content = st.text_area("提示するコンセプトや資料の内容", height=100,
                                      placeholder="例：『一杯50円の高級缶コーヒー』というコンセプトボード...")
    
    # プロンプト生成ボタン
    if st.button("📝 プロンプトを生成する", type="primary"):
        # 参加者文字列
        p_str = "\n".join([f"- 名前: {p['name']}\n  属性: {p['profile']}" for p in st.session_state.participants_list])
        
        # スタイル定義
        style_desc = ""
        if moderator_style == "共感重視（優しく）":
            style_desc = "参加者の発言を肯定し、話しやすい雰囲気を作ってください。"
        elif moderator_style == "追求重視（シビアに）":
            style_desc = "「本当に買いますか？」「建前ではないですか？」と、購入の阻害要因を厳しく追求してください。"
        else:
            style_desc = "ポジティブな意見とネガティブな意見を公平に引き出してください。"

        # 刺激物の指示
        stimulus_instruction = ""
        if stimulus_content:
            stimulus_instruction = f"""
            【重要：刺激物の提示】
            議論の中盤で、以下のコンセプトを参加者に提示し、反応を見てください。
            [提示内容]: {stimulus_content}
            """

        # プロンプト本文
        simulation_prompt = f"""
# 命令
あなたは優秀な脚本家です。以下の設定に基づき、FGI（グループインタビュー）の様子をシミュレーションし、その「会話ログ（脚本）」を出力してください。
あなた一人で「モデレーター」と「参加者全員」の全役を演じ分けてください。

# テーマ
{topic}

# 想定時間
{target_duration}分程度の議論密度

# 登場人物（参加者）
{p_str}

# モデレーターの振る舞い
- スタイル: {moderator_style}
- 指示: {style_desc}
- 進行: アイスブレイク → 現状の悩み → 深掘り → まとめ の順に進めてください。

{stimulus_instruction}

# 参加者の行動指針（リアリティの追求）
1. **忖度しない**: 自分のプロファイルや金銭感覚に合わなければ、はっきりと「買わない」「要らない」と言わせてください。
2. **同調しない**: 他人が褒めていても、自分が納得できなければ反論させてください。
3. **建前と本音**: 「パッケージはいいけど、値段が高いから買わない」といったシビアな消費者心理を反映してください。

# 出力形式
会話形式で出力してください。解説は不要です。
例:
モデレーター: それでは始めます...
田中さん: よろしくお願いします。
...
"""
        st.code(simulation_prompt, language="markdown")
        st.success("上のボックスの右上にあるコピーボタンを押して、Gemini等に貼り付けてください。")

# ==========================================
# Tab 2: 結果の入力
# ==========================================
with tab2:
    st.header("Step 2: 会話ログの取り込み")
    st.markdown("AIが出力した会話ログをここに貼り付けてください。")
    
    fgi_log_input = st.text_area("ここに会話ログを貼り付け", height=400, placeholder="モデレーター: こんにちは...\n田中さん: こんにちは...")
    
    if fgi_log_input:
        st.session_state.fgi_log = fgi_log_input
        st.success("ログを読み込みました。「3️⃣ 分析用プロンプト作成」へ進んでください。")
        
        # 簡易保存機能
        df = pd.DataFrame({"raw_log": [fgi_log_input]})
        now = datetime.datetime.now().strftime('%Y%m%d_%H%M%S')
        csv = df.to_csv(index=False).encode('utf-8_sig')
        st.download_button("ログをCSV保存", data=csv, file_name=f"fgi_raw_log_{now}.csv", mime="text/csv")

# ==========================================
# Tab 3: 分析プロンプト生成
# ==========================================
with tab3:
    st.header("Step 3: インサイト分析")
    
    if "fgi_log" not in st.session_state or not st.session_state.fgi_log:
        st.warning("先に「Step 2」で会話ログを入力してください。")
    else:
        st.markdown("貼り付けられたログを元に、深いインサイトを抽出するためのプロンプトを作成します。")
        
        if st.button("📝 分析用プロンプトを生成", type="primary"):
            # 参加者文字列
            p_str = "\n".join([f"- 名前: {p['name']}\n  属性: {p['profile']}" for p in st.session_state.participants_list])
            
            analysis_prompt = f"""
# 命令
あなたは定性調査のプロフェッショナルです。
以下の「FGI会話ログ」と「参加者プロファイル」を深く読み解き、インサイト分析レポートを作成してください。

# 分析対象
## テーマ
{topic}

## 参加者プロファイル
{p_str}

## 会話ログ
{st.session_state.fgi_log}

# 分析視点（シビアな視点）
1. 参加者の発言の裏にある「本音」や「建前」を見抜いてください。
2. 商品やコンセプトに対する「購入阻害要因（Barrier）」を特定してください。
3. プロファイル（属性・性格）と発言内容の関連性を分析し、「なぜその人がそう言ったのか」という背景（インサイト）を仮説として提示してください。

# 出力フォーマット
マークダウン形式で以下のように出力してください。

## 1. エグゼクティブ・サマリー
(結論)

## 2. 参加者ごとの深層分析
- **[名前]**: [評価]
    - 本音と建前: ...
    - 購買意欲とその理由: ...

## 3. 主要なインサイト・仮説
(3つほど挙げる)

## 4. マーケティング提言
(改善点や訴求ポイント)
"""
            st.code(analysis_prompt, language="markdown")
            st.success("これをコピーして、もう一度Gemini等に貼り付けてください。素晴らしい分析結果が返ってくるはずです！")