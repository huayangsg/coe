/* =========================================================
   网站设定文件 —— 你只需要改这个文件
   Site settings — this is the only file you need to edit.
   改的时候只改引号 "..." 里面的内容或数字，其他符号不要动。
   ========================================================= */
window.SITE_CONFIG = {

  /* ---------- WhatsApp ---------- */
  // 填新加坡号码：65 + 8位号码，不要加空格、+ 号或横线。例如 "6591234567"
  whatsappNumber: "6582658141",
  whatsappMessage: "你好，我想了解 COE renewal 和免费检查",

  /* ---------- 联系方式 ---------- */
  phoneDisplay: "+65 8265 8141",          // 页面上显示的电话
  phoneLink: "+6582658141",               // 点击拨打用的号码（不要空格）
  address: "Carros Centre, 60 Jalan Lam Huat, Singapore",
  unit: "#04-22",                         // 单位号，例如 "#01-23"；不需要就改成 ""
  hours: "By appointment only · 全部需预约",  // 营业时间

  /* ---------- 贷款计算器 ----------
     defaultRate：计算器一开始显示的年利率（flat rate，%）。客户可以自己改。
     maxTenure：贷款最长几年（COE renewal 最长 7 年）。 */
  loan: {
    defaultRate: 2.58,
    maxTenure: 7
  },

  /* ---------- 后备 PQP（自动获取失败时才会用到）----------
     如果网站显示的月份太旧，就去 LTA 官网查最新 PQP，改下面的月份和数字。
     month 格式："年-月"，例如 "2027-01"
     数字不要加 $ 和逗号。 */
  fallbackPQP: {
    month: "2026-12",
    A: 132668,   // Cat A  车 1600cc 以下
    B: 131323,   // Cat B  车 1600cc 以上
    C: 92188,    // Cat C  货车 / 巴士
    D: 11288     // Cat D  摩托车
  }
};
