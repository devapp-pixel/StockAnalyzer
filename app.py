import streamlit as st
import yfinance as yf
import pandas as pd
import plotly.graph_objects as go

# ページ設定
st.set_page_config(page_title="My株価分析", layout="wide")

# URLパラメータから値を取得（共有用）
query_params = st.query_params
default_ticker = query_params.get("ticker", "7203.T")
default_shares = int(query_params.get("shares", 100))
default_price = float(query_params.get("price", 2000))

# サイドバー設定
st.sidebar.header("ポートフォリオ設定")
ticker = st.sidebar.text_input("銘柄コード", value=default_ticker)
shares = st.sidebar.number_input("保有株数", value=default_shares)
buy_price = st.sidebar.number_input("平均取得単価", value=default_price)

# 共有用URLの生成機能
current_params = f"?ticker={ticker}&shares={shares}&price={buy_price}"
st.sidebar.markdown("### 共有用リンク")
st.sidebar.code(f"https://share.streamlit.io/[あなたのユーザー名]/[リポジトリ名]/main{current_params}", language="text")
st.sidebar.caption("※アプリ公開後に上記のURLをコピーして使ってください")

# メイン処理
st.title(f"📈 {ticker} 株価分析")

try:
    # Yahoo Financeからデータ取得
    stock = yf.Ticker(ticker)
    hist = stock.history(period="1y")

    if hist.empty:
        st.error("データが見つかりません。銘柄コードを確認してください（例: 7203.T）")
    else:
        # 最新価格と損益計算
        current_price = hist['Close'].iloc[-1]
        current_value = current_price * shares
        invest_value = buy_price * shares
        profit_loss = current_value - invest_value
        pl_percent = (profit_loss / invest_value * 100) if invest_value != 0 else 0

        # メトリクス表示
        col1, col2, col3 = st.columns(3)
        col1.metric("現在値", f"{current_price:,.0f} 円")
        col2.metric("評価額", f"{current_value:,.0f} 円")
        col3.metric("損益", f"{profit_loss:+,.0f} 円", f"{pl_percent:+.2f}%")

        # チャート表示
        fig = go.Figure()
        fig.add_trace(go.Candlestick(x=hist.index,
                        open=hist['Open'], high=hist['High'],
                        low=hist['Low'], close=hist['Close'],
                        name='株価'))
        
        # 取得単価ライン
        fig.add_hline(y=buy_price, line_dash="dash", line_color="orange", annotation_text="取得単価")
        
        fig.update_layout(height=500, xaxis_rangeslider_visible=False)
        st.plotly_chart(fig, use_container_width=True)

        # 企業情報
        with st.expander("企業概要を見る"):
            info = stock.info
            st.write(info.get('longBusinessSummary', '情報がありません'))

except Exception as e:
    st.error(f"エラーが発生しました: {e}")