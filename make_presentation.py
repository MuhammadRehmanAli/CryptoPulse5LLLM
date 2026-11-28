import os
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.enum.text import PP_ALIGN
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE

def build_presentation(output_path="docs/CryptoPulse_5LLM_Presentation.pptx"):
    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)

    # Color Palette: Dark Institutional Bloomberg Theme
    C_BG = RGBColor(11, 14, 20)          # #0B0E14
    C_PANEL = RGBColor(17, 20, 28)       # #11141C
    C_BORDER = RGBColor(30, 36, 48)      # #1E2430
    C_WHITE = RGBColor(240, 246, 252)    # #F0F6FC
    C_GRAY = RGBColor(139, 148, 158)     # #8B949E
    C_MUTED = RGBColor(83, 92, 106)      # #535C6A
    C_BULL = RGBColor(8, 153, 129)       # #089981 (Teal Green)
    C_BEAR = RGBColor(242, 54, 69)       # #F23645 (Crimson Red)
    C_BLUE = RGBColor(41, 98, 255)       # #2962FF (Accent Blue)
    C_AMBER = RGBColor(255, 152, 0)      # #FF9800

    def apply_slide_bg(slide):
        bg_shape = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, 0, 0, Inches(13.333), Inches(7.5))
        bg_shape.fill.solid()
        bg_shape.fill.fore_color.rgb = C_BG
        bg_shape.line.fill.background()
        return bg_shape

    def add_header(slide, tag_text, title_text):
        # Category Tag
        tag_box = slide.shapes.add_textbox(Inches(0.8), Inches(0.45), Inches(11.7), Inches(0.35))
        tf_t = tag_box.text_frame
        tf_t.word_wrap = True
        p_t = tf_t.paragraphs[0]
        p_t.text = tag_text.upper()
        p_t.font.name = "Consolas"
        p_t.font.size = Pt(11)
        p_t.font.bold = True
        p_t.font.color.rgb = C_BLUE

        # Main Title
        title_box = slide.shapes.add_textbox(Inches(0.8), Inches(0.75), Inches(11.7), Inches(0.7))
        tf = title_box.text_frame
        tf.word_wrap = True
        p = tf.paragraphs[0]
        p.text = title_text
        p.font.name = "Arial"
        p.font.size = Pt(24)
        p.font.bold = True
        p.font.color.rgb = C_WHITE

        # Divider line
        line = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.8), Inches(1.5), Inches(11.733), Inches(0.02))
        line.fill.solid()
        line.fill.fore_color.rgb = C_BORDER
        line.line.fill.background()

    # ==========================================
    # SLIDE 1: TITLE SLIDE (Cover)
    # ==========================================
    s1 = prs.slides.add_slide(prs.slide_layouts[6])
    apply_slide_bg(s1)

    # Accent Top Strip
    strip = s1.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0), Inches(0), Inches(13.333), Inches(0.08))
    strip.fill.solid()
    strip.fill.fore_color.rgb = C_BLUE
    strip.line.fill.background()

    # System Tag
    box_tag = s1.shapes.add_textbox(Inches(1.0), Inches(1.3), Inches(11.3), Inches(0.4))
    p = box_tag.text_frame.paragraphs[0]
    p.text = "DATA VISUALIZATION // CAPSTONE PROJECT"
    p.font.name = "Consolas"
    p.font.size = Pt(13)
    p.font.bold = True
    p.font.color.rgb = C_BLUE

    # Main Project Title
    box_main = s1.shapes.add_textbox(Inches(1.0), Inches(1.75), Inches(11.3), Inches(1.4))
    tf = box_main.text_frame
    tf.word_wrap = True
    p = tf.paragraphs[0]
    p.text = "CryptoPulse 5LLM"
    p.font.name = "Arial"
    p.font.size = Pt(46)
    p.font.bold = True
    p.font.color.rgb = C_WHITE

    # Subtitle
    box_sub = s1.shapes.add_textbox(Inches(1.0), Inches(2.95), Inches(11.3), Inches(1.2))
    tf = box_sub.text_frame
    tf.word_wrap = True
    p = tf.paragraphs[0]
    p.text = "Real-Time Multi-Exchange Ingestion & Five-Model AI Consensus Terminal"
    p.font.name = "Arial"
    p.font.size = Pt(20)
    p.font.color.rgb = C_GRAY

    # Formal Academic Subtitle
    p2 = tf.add_paragraph()
    p2.text = "Academic Focus: Multi-Website REST Integration • Interactive Financial Visualization • Parallel LLM Benchmarking"
    p2.font.name = "Consolas"
    p2.font.size = Pt(11)
    p2.font.color.rgb = C_MUTED
    p2.space_before = Pt(8)

    # 3 Pillars Summary Cards
    cards_data = [
        ("01 // MULTI-SOURCE INGESTION", "Live simultaneous REST feeds from Binance, Coinbase, & Kraken with real-time arbitrage spreads."),
        ("02 // FINANCIAL VISUALIZATION", "Interactive OHLC candlesticks with EMA 20/50 overlays, volume bars, & micro-spread divergence meters."),
        ("03 // 5-LLM PARALLEL ENGINE", "Concurrent multi-model analysis across Qwen 3.8, Allam 2, Gemini 3.6, Gemini 3.5, & Gemini 3.1.")
    ]
    card_w = Inches(3.6)
    for i, (head, desc) in enumerate(cards_data):
        x = Inches(1.0 + (i * 3.85))
        card = s1.shapes.add_shape(MSO_SHAPE.RECTANGLE, x, Inches(4.5), card_w, Inches(1.9))
        card.fill.solid()
        card.fill.fore_color.rgb = C_PANEL
        card.line.color.rgb = C_BORDER
        card.line.width = Pt(1)

        cbox = s1.shapes.add_textbox(x + Inches(0.15), Inches(4.6), card_w - Inches(0.3), Inches(1.7))
        ctf = cbox.text_frame
        ctf.word_wrap = True
        cp1 = ctf.paragraphs[0]
        cp1.text = head
        cp1.font.name = "Consolas"
        cp1.font.size = Pt(11)
        cp1.font.bold = True
        cp1.font.color.rgb = C_BLUE

        cp2 = ctf.add_paragraph()
        cp2.text = desc
        cp2.font.name = "Arial"
        cp2.font.size = Pt(11)
        cp2.font.color.rgb = C_GRAY
        cp2.space_before = Pt(6)

    # Footer Metadata
    box_foot = s1.shapes.add_textbox(Inches(1.0), Inches(6.75), Inches(11.3), Inches(0.4))
    p = box_foot.text_frame.paragraphs[0]
    p.text = "Author: Solo Developer | Cost Profile: 100% Free / Zero Paid Subscriptions / Open Public APIs"
    p.font.name = "Consolas"
    p.font.size = Pt(10)
    p.font.color.rgb = C_MUTED

    # ==========================================
    # SLIDE 2: THE PROBLEM & CORE CONCEPT
    # ==========================================
    s2 = prs.slides.add_slide(prs.slide_layouts[6])
    apply_slide_bg(s2)
    add_header(s2, "01 // Problem & Concept", "Why Multi-Source Ingestion & Multi-LLM Analytics Matter")

    # Left Column: Market Fragmentation
    left_card = s2.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.8), Inches(1.8), Inches(5.6), Inches(5.0))
    left_card.fill.solid()
    left_card.fill.fore_color.rgb = C_PANEL
    left_card.line.color.rgb = C_BORDER
    left_card.line.width = Pt(1)

    tf_l = s2.shapes.add_textbox(Inches(1.1), Inches(2.0), Inches(5.0), Inches(4.5)).text_frame
    tf_l.word_wrap = True
    p = tf_l.paragraphs[0]
    p.text = "THE PROBLEM IN QUANTITATIVE FINANCE"
    p.font.name = "Consolas"
    p.font.size = Pt(13)
    p.font.bold = True
    p.font.color.rgb = C_BEAR

    bullet_points_l = [
        ("Cross-Exchange Fragmentation", "Crypto assets do not trade on a centralized exchange. Prices on Binance, Coinbase, and Kraken diverge constantly due to geographical liquidity and institutional order flows."),
        ("Single-Source Blindspots", "Dashboards tracking only one exchange miss arbitrage spreads and misprice true execution costs."),
        ("Single-Model AI Hallucinations", "Using a single LLM creates confirmation bias. A model might flag a 0.2% price dip as a breakdown, while ignoring institutional order book absorption.")
    ]
    for title, body in bullet_points_l:
        p_t = tf_l.add_paragraph()
        p_t.text = f"• {title}"
        p_t.font.name = "Arial"
        p_t.font.size = Pt(12)
        p_t.font.bold = True
        p_t.font.color.rgb = C_WHITE
        p_t.space_before = Pt(12)

        p_b = tf_l.add_paragraph()
        p_b.text = body
        p_b.font.name = "Arial"
        p_b.font.size = Pt(11)
        p_b.font.color.rgb = C_GRAY
        p_b.space_before = Pt(2)

    # Right Column: The CryptoPulse Solution
    right_card = s2.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(6.8), Inches(1.8), Inches(5.7), Inches(5.0))
    right_card.fill.solid()
    right_card.fill.fore_color.rgb = C_PANEL
    right_card.line.color.rgb = C_BORDER
    right_card.line.width = Pt(1)

    tf_r = s2.shapes.add_textbox(Inches(7.1), Inches(2.0), Inches(5.1), Inches(4.5)).text_frame
    tf_r.word_wrap = True
    p = tf_r.paragraphs[0]
    p.text = "THE CRYPTOPULSE 5LLM SOLUTION"
    p.font.name = "Consolas"
    p.font.size = Pt(13)
    p.font.bold = True
    p.font.color.rgb = C_BULL

    bullet_points_r = [
        ("Simultaneous Tri-Exchange Ingestion", "Queries Binance, Coinbase, and Kraken in parallel threads to compute true real-time spread ($ and %) and optimal buy/sell routing."),
        ("5-LLM Decision Consensus", "Broadcasts identical live snapshots across five distinct LLM architectures to calculate model agreement vs divergence."),
        ("100% Free Zero-Auth Pipeline", "Zero API keys needed for market data. Completely reproducible without credit cards or paid services.")
    ]
    for title, body in bullet_points_r:
        p_t = tf_r.add_paragraph()
        p_t.text = f"✔ {title}"
        p_t.font.name = "Arial"
        p_t.font.size = Pt(12)
        p_t.font.bold = True
        p_t.font.color.rgb = C_WHITE
        p_t.space_before = Pt(12)

        p_b = tf_r.add_paragraph()
        p_b.text = body
        p_b.font.name = "Arial"
        p_b.font.size = Pt(11)
        p_b.font.color.rgb = C_GRAY
        p_b.space_before = Pt(2)

    # ==========================================
    # SLIDE 3: DATA ARCHITECTURE & INGESTION
    # ==========================================
    s3 = prs.slides.add_slide(prs.slide_layouts[6])
    apply_slide_bg(s3)
    add_header(s3, "02 // System Architecture", "Concurrent Multi-Source Data Ingestion Engine")

    # 4 Data Source Cards
    sources = [
        ("BINANCE REST API", "api.binance.com/api/v3", "GLOBAL SPOT", "Provides live ticker, 24h quote volume, 24h high/low delta, and 80-bar OHLCV klines for charts."),
        ("COINBASE ADVANCED", "api.exchange.coinbase.com", "US INSTITUTIONAL", "Provides real-time US institutional pricing, active order book top Bid, and lowest Ask prices."),
        ("KRAKEN PUBLIC API", "api.kraken.com/0/public", "EU / GLOBAL", "Provides European liquidity benchmark, Volume-Weighted Average Price (VWAP), and daily turnover."),
        ("ALTERNATIVE.ME", "api.alternative.me/fng", "MARKET SENTIMENT", "Multi-factor market sentiment index (0-100) quantifying Extreme Fear vs Extreme Greed.")
    ]
    card_w = Inches(2.75)
    for i, (name, endpoint, badge, desc) in enumerate(sources):
        x = Inches(0.8 + (i * 2.98))
        c = s3.shapes.add_shape(MSO_SHAPE.RECTANGLE, x, Inches(1.8), card_w, Inches(3.2))
        c.fill.solid()
        c.fill.fore_color.rgb = C_PANEL
        c.line.color.rgb = C_BORDER
        c.line.width = Pt(1)

        t = s3.shapes.add_textbox(x + Inches(0.12), Inches(1.95), card_w - Inches(0.24), Inches(2.9)).text_frame
        t.word_wrap = True
        p1 = t.paragraphs[0]
        p1.text = name
        p1.font.name = "Consolas"
        p1.font.size = Pt(11)
        p1.font.bold = True
        p1.font.color.rgb = C_BLUE

        p2 = t.add_paragraph()
        p2.text = f"ROLE: {badge}"
        p2.font.name = "Consolas"
        p2.font.size = Pt(9)
        p2.font.bold = True
        p2.font.color.rgb = C_BULL
        p2.space_before = Pt(3)

        p_ep = t.add_paragraph()
        p_ep.text = endpoint
        p_ep.font.name = "Consolas"
        p_ep.font.size = Pt(8)
        p_ep.font.color.rgb = C_MUTED
        p_ep.space_before = Pt(2)

        p3 = t.add_paragraph()
        p3.text = desc
        p3.font.name = "Arial"
        p3.font.size = Pt(10)
        p3.font.color.rgb = C_GRAY
        p3.space_before = Pt(8)

    # Bottom Ingestion Formula Bar
    calc_bar = s3.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.8), Inches(5.3), Inches(11.7), Inches(1.5))
    calc_bar.fill.solid()
    calc_bar.fill.fore_color.rgb = C_PANEL
    calc_bar.line.color.rgb = C_BLUE
    calc_bar.line.width = Pt(1)

    t_calc = s3.shapes.add_textbox(Inches(1.0), Inches(5.4), Inches(11.3), Inches(1.3)).text_frame
    t_calc.word_wrap = True
    p = t_calc.paragraphs[0]
    p.text = "REAL-TIME ARBITRAGE & SPREAD COMPUTATION PIPELINE"
    p.font.name = "Consolas"
    p.font.size = Pt(11)
    p.font.bold = True
    p.font.color.rgb = C_WHITE

    p2 = t_calc.add_paragraph()
    p2.text = "• Mathematical Normalization:   Spread ($) = Max(P_Binance, P_Coinbase, P_Kraken) - Min(P_Binance, P_Coinbase, P_Kraken)"
    p2.font.name = "Consolas"
    p2.font.size = Pt(11)
    p2.font.color.rgb = C_BULL
    p2.space_before = Pt(4)

    p3 = t_calc.add_paragraph()
    p3.text = "• Multi-Asset Matrix:   Concurrent ThreadPoolExecutor polls all 8 liquid pairs (BTC, ETH, SOL, XRP, ADA, DOGE, AVAX, LINK) in < 1.2s."
    p3.font.name = "Consolas"
    p3.font.size = Pt(11)
    p3.font.color.rgb = C_GRAY
    p3.space_before = Pt(4)

    # ==========================================
    # SLIDE 4: THE FIVE-MODEL AI ENGINE
    # ==========================================
    s4 = prs.slides.add_slide(prs.slide_layouts[6])
    apply_slide_bg(s4)
    add_header(s4, "03 // AI Integration", "Five-Model Parallel LLM Consensus Engine")

    models = [
        ("Qwen 3.8 27B", "Groq Cloud", "QUANTITATIVE PATTERNS", "Evaluates multi-exchange price action, volatility clustering, and order book momentum."),
        ("Allam 2 7B", "Groq Cloud", "SENTIMENT & SKEW", "Specialized in market mood, counter-trend risks, and extreme fear/greed divergence."),
        ("Gemini 3.6 Flash", "Google GenAI", "MACRO LIQUIDITY", "Analyzes global liquidity conditions, cross-venue depth, and capital flow distribution."),
        ("Gemini 3.5 Flash-Lite", "Google GenAI", "RISK & VOLATILITY", "High-speed real-time risk assessment, support/resistance breaches, and liquidation risk."),
        ("Gemini 3.1 Flash-Lite", "Google GenAI", "ARBITRAGE STRATEGY", "Detects inter-exchange pricing inefficiencies, net spread viability, and execution fees.")
    ]
    card_w = Inches(2.2)
    for i, (name, prov, role, desc) in enumerate(models):
        x = Inches(0.8 + (i * 2.38))
        m_card = s4.shapes.add_shape(MSO_SHAPE.RECTANGLE, x, Inches(1.8), card_w, Inches(3.6))
        m_card.fill.solid()
        m_card.fill.fore_color.rgb = C_PANEL
        m_card.line.color.rgb = C_BORDER
        m_card.line.width = Pt(1)

        t = s4.shapes.add_textbox(x + Inches(0.1), Inches(1.95), card_w - Inches(0.2), Inches(3.3)).text_frame
        t.word_wrap = True
        p1 = t.paragraphs[0]
        p1.text = name
        p1.font.name = "Arial"
        p1.font.size = Pt(12)
        p1.font.bold = True
        p1.font.color.rgb = C_WHITE

        p_prov = t.add_paragraph()
        p_prov.text = f"[{prov}]"
        p_prov.font.name = "Consolas"
        p_prov.font.size = Pt(9)
        p_prov.font.bold = True
        p_prov.font.color.rgb = C_BLUE
        p_prov.space_before = Pt(2)

        p_r = t.add_paragraph()
        p_r.text = f"SPECIALTY:\n{role}"
        p_r.font.name = "Consolas"
        p_r.font.size = Pt(8.5)
        p_r.font.bold = True
        p_r.font.color.rgb = C_AMBER
        p_r.space_before = Pt(6)

        p_d = t.add_paragraph()
        p_d.text = desc
        p_d.font.name = "Arial"
        p_d.font.size = Pt(9.5)
        p_d.font.color.rgb = C_GRAY
        p_d.space_before = Pt(6)

    # Prompt Protocol & Consensus Metric
    p_box = s4.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.8), Inches(5.65), Inches(11.7), Inches(1.2))
    p_box.fill.solid()
    p_box.fill.fore_color.rgb = C_PANEL
    p_box.line.color.rgb = C_BORDER
    p_box.line.width = Pt(1)

    t_p = s4.shapes.add_textbox(Inches(1.0), Inches(5.72), Inches(11.3), Inches(1.0)).text_frame
    t_p.word_wrap = True
    p = t_p.paragraphs[0]
    p.text = "PARALLEL CONCURRENT EXECUTION PROTOCOL"
    p.font.name = "Consolas"
    p.font.size = Pt(10)
    p.font.bold = True
    p.font.color.rgb = C_BLUE

    p2 = t_p.add_paragraph()
    p2.text = "All five models receive the exact same micro-second snapshot: Live Binance/Coinbase/Kraken prices, current spread $, volume, and Sentiment score. Each returns: 1) Verdict (Bullish/Bearish/Neutral), 2) Risk Level (Low/Med/High), and 3) Quantitative observation."
    p2.font.name = "Arial"
    p2.font.size = Pt(10)
    p2.font.color.rgb = C_GRAY
    p2.space_before = Pt(3)

    # ==========================================
    # SLIDE 5: VISUALIZATION TERMINAL & DEMO
    # ==========================================
    s5 = prs.slides.add_slide(prs.slide_layouts[6])
    apply_slide_bg(s5)
    add_header(s5, "04 // Visualization Terminal", "Zero-Slop Institutional Interface & Visual Hierarchy")

    features = [
        ("VENUE INGESTION TABLE", "Dense tabular layout contrasting exact prices, 24h volume, bids/asks, and routing status (BEST BUY vs HIGH SELL) across all 3 exchanges simultaneously."),
        ("INTERACTIVE OHLC TERMINAL", "Plotly candlestick engine with dynamic EMA 20 & EMA 50 overlays, synchronized volume histogram, and crosshair inspection."),
        ("SPREAD DIVERGENCE METER", "Horizontal micro-spread bar chart spotlighting exact dollar divergence from the baseline venue for immediate arbitrage identification."),
        ("MULTI-ASSET MATRIX", "Full 8-cryptocurrency live scanner tracking cross-exchange discrepancies across BTC, ETH, SOL, XRP, ADA, DOGE, AVAX, and LINK.")
    ]
    for i, (title, desc) in enumerate(features):
        col = i % 2
        row = i // 2
        x = Inches(0.8 + (col * 5.95))
        y = Inches(1.8 + (row * 2.45))
        
        card = s5.shapes.add_shape(MSO_SHAPE.RECTANGLE, x, y, Inches(5.75), Inches(2.2))
        card.fill.solid()
        card.fill.fore_color.rgb = C_PANEL
        card.line.color.rgb = C_BORDER
        card.line.width = Pt(1)

        t = s5.shapes.add_textbox(x + Inches(0.15), y + Inches(0.15), Inches(5.45), Inches(1.9)).text_frame
        t.word_wrap = True
        p1 = t.paragraphs[0]
        p1.text = f"0{i+1} // {title}"
        p1.font.name = "Consolas"
        p1.font.size = Pt(11)
        p1.font.bold = True
        p1.font.color.rgb = C_BULL if i == 0 else (C_BLUE if i == 1 else C_AMBER)

        p2 = t.add_paragraph()
        p2.text = desc
        p2.font.name = "Arial"
        p2.font.size = Pt(11)
        p2.font.color.rgb = C_GRAY
        p2.space_before = Pt(6)

    # ==========================================
    # SLIDE 6: CONCLUSION & RUBRIC VALIDATION
    # ==========================================
    s6 = prs.slides.add_slide(prs.slide_layouts[6])
    apply_slide_bg(s6)
    add_header(s6, "05 // Project Conclusion", "Summary of Achievements & Technical Compliance")

    # Left Summary Card
    sum_card = s6.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.8), Inches(1.8), Inches(5.6), Inches(4.9))
    sum_card.fill.solid()
    sum_card.fill.fore_color.rgb = C_PANEL
    sum_card.line.color.rgb = C_BORDER
    sum_card.line.width = Pt(1)

    tf_s = s6.shapes.add_textbox(Inches(1.05), Inches(2.0), Inches(5.1), Inches(4.5)).text_frame
    tf_s.word_wrap = True
    p = tf_s.paragraphs[0]
    p.text = "CORE CONTRIBUTIONS & TAKEAWAYS"
    p.font.name = "Consolas"
    p.font.size = Pt(12)
    p.font.bold = True
    p.font.color.rgb = C_BLUE

    points = [
        ("Multi-Exchange Liquidity Discovery", "Demonstrated that even in liquid markets like BTC and ETH, significant price spreads ($50-$150) exist continuously between US and European venues."),
        ("Multi-Model Intelligence", "Showed that combining lightweight quantitative models (Qwen 27B) with multimodal reasoning models (Gemini Flash) produces superior market assessments than any single LLM."),
        ("Production Financial UI", "Eliminated generic AI dashboard templates in favor of a purpose-built Bloomberg-inspired trading terminal.")
    ]
    for h, b in points:
        pt = tf_s.add_paragraph()
        pt.text = f"• {h}"
        pt.font.name = "Arial"
        pt.font.size = Pt(11)
        pt.font.bold = True
        pt.font.color.rgb = C_WHITE
        pt.space_before = Pt(10)

        pb = tf_s.add_paragraph()
        pb.text = b
        pb.font.name = "Arial"
        pb.font.size = Pt(10.5)
        pb.font.color.rgb = C_GRAY
        pb.space_before = Pt(2)

    # Right Rubric Card
    rubric_card = s6.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(6.8), Inches(1.8), Inches(5.7), Inches(4.9))
    rubric_card.fill.solid()
    rubric_card.fill.fore_color.rgb = C_PANEL
    rubric_card.line.color.rgb = C_BORDER
    rubric_card.line.width = Pt(1)

    tf_r = s6.shapes.add_textbox(Inches(7.05), Inches(2.0), Inches(5.2), Inches(4.5)).text_frame
    tf_r.word_wrap = True
    p = tf_r.paragraphs[0]
    p.text = "COURSE RUBRIC COMPLIANCE MATRIX"
    p.font.name = "Consolas"
    p.font.size = Pt(12)
    p.font.bold = True
    p.font.color.rgb = C_BULL

    checklist = [
        ("Multi-Source Web Data Integration", "Binance, Coinbase, Kraken, & Alternative.me live REST streams."),
        ("Real-Time Interactive Visualization", "Dual-panel Plotly terminal with OHLC candles, EMAs, & micro-spreads."),
        ("Five (5) LLM Models Integration", "Parallel inference across Qwen 3.8, Allam 2, Gemini 3.6, 3.5, & 3.1."),
        ("Zero Cost / Free-Tier APIs Only", "100% open public endpoints + free Groq & Google AI Studio keys."),
        ("Live Operational Dashboard", "Fully functioning Streamlit server running at http://localhost:8501.")
    ]
    for h, b in checklist:
        pt = tf_r.add_paragraph()
        pt.text = f"✔ {h}"
        pt.font.name = "Arial"
        pt.font.size = Pt(11)
        pt.font.bold = True
        pt.font.color.rgb = C_WHITE
        pt.space_before = Pt(8)

        pb = tf_r.add_paragraph()
        pb.text = b
        pb.font.name = "Arial"
        pb.font.size = Pt(10)
        pb.font.color.rgb = C_GRAY
        pb.space_before = Pt(2)

    # Save
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    prs.save(output_path)
    print(f"Presentation saved successfully to {output_path}")

if __name__ == "__main__":
    build_presentation()
