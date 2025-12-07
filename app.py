import streamlit as st
import google.generativeai as genai

# ページ設定
st.set_page_config(page_title="AI Website Builder 🚀", page_icon="🚀", layout="wide")

# セッション状態の初期化
if "messages" not in st.session_state:
    st.session_state.messages = []
if "generated_html" not in st.session_state:
    st.session_state.generated_html = ""

# サイドバー設定
with st.sidebar:
    st.header("設定")
    st.caption(f"Lib Version: {genai.__version__}")
    
    # APIキーの読み込み (Secrets)
    try:
        api_key = st.secrets["GEMINI_API_KEY"]
    except FileNotFoundError: # ローカル実行時などsecrets.tomlが無い場合
        api_key = None
    except KeyError: # ファイルはあるがキーが無い場合
        api_key = None
        
    if not api_key:
        st.error("管理者に問い合わせてください（APIキー設定エラー）")
        st.stop()
    
    # モデル選択
    model_options = ["gemini-2.5-pro", "gemini-2.5-flash", "gemini-2.0-flash", "gemini-2.0-pro-exp-02-05", "gemini-pro-latest", "gemini-1.5-pro", "gemini-1.5-flash", "その他（手動入力）"]
    selected_option = st.selectbox("モデルを選択", model_options)
    
    if selected_option == "その他（手動入力）":
        model_name = st.text_input("モデルIDを入力", value="gemini-2.0-flash-exp")
    else:
        model_name = selected_option

    # クリアボタン
    if st.button("会話とリセット"):
        st.session_state.messages = []
        st.session_state.generated_html = ""
        st.rerun()

    # ダウンロードボタン（HTMLがある場合のみ）
    if st.session_state.generated_html:
        st.download_button(
            label="HTMLをダウンロード",
            data=st.session_state.generated_html,
            file_name="index.html",
            mime="text/html"
        )

# メインレイアウト（2カラム）
col1, col2 = st.columns([1, 1])

# --- 左カラム：チャットエリア ---
with col1:
    st.subheader("チャットで指示 💬")
    
    # チャット履歴の表示
    for message in st.session_state.messages:
        with st.chat_message(message["role"]):
            st.markdown(message["content"])

# --- 右カラム：プレビューエリア ---
with col2:
    st.subheader("プレビュー 👁️")
    if st.session_state.generated_html:
        st.components.v1.html(st.session_state.generated_html, height=600, scrolling=True)
        with st.expander("コードを表示"):
            st.code(st.session_state.generated_html, language="html")
    else:
        st.info("左下のチャット入力欄から、作りたいサイトのイメージを伝えてください。")

# --- チャット入力ハンドリング ---
if prompt := st.chat_input("例: 黒ベースのカフェのサイトを作って"):
    # ユーザーのメッセージを表示・保存
        st.session_state.messages.append({"role": "user", "content": prompt})
        with col1:
            with st.chat_message("user"):
                st.markdown(prompt)

        # AI生成処理
        try:
            genai.configure(api_key=api_key)
            model = genai.GenerativeModel(model_name)
            
            # プロンプトの構築
            system_instruction = """
            あなたは熟練のWebデザイナー兼開発者です。
            ユーザーの要望に応じて、単一のHTMLファイル（CSS/JS込み）を作成・修正します。
            
            【ルール】
            1. 出力は**HTMLコードのみ**を行ってください。解説や挨拶は不要です。
            2. 必ず ```html ... ``` のコードブロックで囲んでください。
            3. CSSは内部スタイルシート(<style>)、JSは内部スクリプト(<script>)として記述してください。
            4. 画像はUnsplash等のプレースホルダーを使用してください。
            """

            # 過去の文脈を含める（簡易的な履歴または現在のHTMLをコンテキストとして渡す）
            # 今回は「現在のHTML」と「新しい指示」を強く結びつける
            content_parts = [system_instruction]
            
            if st.session_state.generated_html:
                content_parts.append(f"【現在のHTMLコード】:\n{st.session_state.generated_html}")
                content_parts.append(f"【修正指示】:\n{prompt}\n\n上記のHTMLをユーザーの指示に従って修正し、完全な新しいHTMLコードを出力してください。")
            else:
                content_parts.append(f"【新規作成指示】:\n{prompt}\n\nこの指示に基づいて、モダンで魅力的なWebサイトのHTMLコードを作成してください。")

            full_prompt = "\n\n".join(content_parts)

            with col1:
                with st.chat_message("assistant"):
                    with st.spinner("AIがデザイン中... 🎨"):
                        response = model.generate_content(full_prompt)
                        generated_text = response.text
                        
                        # HTML抽出ロジック
                        html_code = generated_text
                        if "```html" in html_code:
                            html_code = html_code.split("```html")[1]
                        if "```" in html_code:
                            html_code = html_code.split("```")[0]
                        html_code = html_code.strip()
                        
                        # 保存
                        st.session_state.generated_html = html_code
                        st.session_state.messages.append({"role": "assistant", "content": "サイトを更新しました！プレビューを確認してください。"})
                        st.markdown("サイトを更新しました！プレビューを確認してください。")
            
            # プレビュー更新のためにリラン
            st.rerun()

        except Exception as e:
            error_msg = str(e)
            with col1:
                if "429" in error_msg or "quota" in error_msg.lower():
                    st.error("⚠️ API制限に達しました。モデルを『gemini-2.5-flash』等に変更するか、少し時間を置いてください。")
                else:
                    st.error(f"エラー: {error_msg}")
