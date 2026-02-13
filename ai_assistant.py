"""Gemini AI assistant with portfolio context injection."""

# Prefer new google-genai SDK; fall back to deprecated google-generativeai
HAS_GENAI = False
_USE_NEW_SDK = False

try:
    from google import genai as _genai_new
    HAS_GENAI = True
    _USE_NEW_SDK = True
except ImportError:
    try:
        import google.generativeai as _genai_old
        HAS_GENAI = True
    except ImportError:
        pass

SYSTEM_PROMPT = """\
你是一位专业的智能投顾助手，服务于个人投资者。

职责：
1. 基于用户的实时持仓数据和市场信息，提供客观的投资分析。
2. 解读市场趋势、个股基本面和技术面。
3. 提供风险提示和资产配置建议。

规则：
- 使用中文回答，简洁专业，条理清晰。
- 给出建议时注明"仅供参考，不构成投资建议"。
- 区分美股和A股市场特点。
- 信息不足时如实告知。
"""


class AIAssistant:
    def __init__(self, api_key: str, model_name: str = "gemini-2.0-flash"):
        if not HAS_GENAI:
            raise ImportError(
                "请安装 Gemini SDK: pip install google-genai"
            )
        self.model_name = model_name

        if _USE_NEW_SDK:
            # new google-genai SDK
            self.client = _genai_new.Client(api_key=api_key)
            self.chat = self.client.chats.create(model=model_name)
        else:
            # legacy google-generativeai SDK
            _genai_old.configure(api_key=api_key)
            model = _genai_old.GenerativeModel(model_name)
            self.chat = model.start_chat(history=[])
            self.client = None

    # ── Build portfolio context string ───────────────────────────

    def build_context(self, holdings: list[dict], quotes: dict,
                      exchange_rate: float = 7.25) -> str:
        if not holdings:
            return "\n当前持仓：无\n"

        lines = ["\n## 当前持仓概况\n"]
        total_value_cny = 0.0
        total_cost_cny = 0.0

        for h in holdings:
            sym = h["symbol"]
            q = quotes.get(sym, {})
            price = q.get("current_price", 0)
            prev = q.get("previous_close", price)
            cur = q.get("currency", h.get("currency", "USD"))
            cur_norm = "CNY" if cur.upper() == "CNH" else cur.upper()
            if cur_norm == "USD":
                rate = exchange_rate
            elif cur_norm == "HKD":
                rate = exchange_rate / 7.8  # approximate HKD->CNY
            else:
                rate = 1.0

            mv = price * h["quantity"]
            cost = h["cost_basis"] * h["quantity"]
            pnl = mv - cost
            pnl_pct = (pnl / cost * 100) if cost else 0
            daily = (price - prev) * h["quantity"]

            total_value_cny += mv * rate
            total_cost_cny += cost * rate

            lines.append(
                f"- **{sym}** ({q.get('name', h.get('name', sym))}): "
                f"持仓 {h['quantity']} 股, 成本 {h['cost_basis']:.2f} {cur}, "
                f"现价 {price:.2f} {cur}, "
                f"盈亏 {pnl:+.2f} ({pnl_pct:+.1f}%), "
                f"今日变动 {daily:+.2f} | "
                f"行业: {q.get('sector', 'N/A')}-{q.get('industry', 'N/A')}"
            )

        total_pnl = total_value_cny - total_cost_cny
        pnl_pct = (total_pnl / total_cost_cny * 100) if total_cost_cny else 0
        lines.append(f"\n**总市值 (CNY)**: ¥{total_value_cny:,.0f}")
        lines.append(f"**总盈亏 (CNY)**: ¥{total_pnl:+,.0f} ({pnl_pct:+.1f}%)")
        lines.append(f"**当前汇率**: 1 USD = {exchange_rate:.2f} CNY\n")
        return "\n".join(lines)

    # ── Ask Gemini ───────────────────────────────────────────────

    def ask(self, question: str, context: str = "") -> str:
        prompt = SYSTEM_PROMPT + context + "\n\n用户提问: " + question
        try:
            resp = self.chat.send_message(prompt)
            return resp.text
        except Exception as e:
            return f"AI 请求失败: {e}"
