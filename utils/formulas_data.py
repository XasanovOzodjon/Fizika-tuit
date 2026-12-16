"""Structured physics formulas, captions, and PNG card paths from the 4 course manuals."""

from dataclasses import dataclass
from pathlib import Path

_PROJECT_ROOT = Path(__file__).resolve().parent.parent
_IMAGES_DIR = _PROJECT_ROOT / "data" / "formulas_img"


@dataclass(frozen=True, slots=True)
class FormulaPage:
    """A single formula cheat-sheet page with PNG card and decorated Telegram HTML."""

    title: str
    caption_html: str
    body_html: str
    image_filename: str

    @property
    def image_path(self) -> Path:
        return _IMAGES_DIR / self.image_filename


@dataclass(frozen=True, slots=True)
class FormulaTopic:
    """A physics course section containing subtopic formula pages."""

    slug: str
    title: str
    emoji: str
    pages: tuple[FormulaPage, ...]


FORMULA_TOPICS: tuple[FormulaTopic, ...] = (
    FormulaTopic(
        slug="mexanika",
        title="Mexanika",
        emoji="⚙️",
        pages=(
            FormulaPage(
                title="1. Kinematika va dinamika",
                image_filename="mexanika_0.png",
                caption_html=(
                    "⚙️ <b>Mexanika • 1/3: Kinematika va dinamika</b>\n\n"
                    "<blockquote>"
                    "📌 <b>Asosiy formulalar:</b>\n"
                    "• Tezlanish: <code>a_τ = dv/dt</code>, <code>a_n = v²/R</code>\n"
                    "• Tekis tezlanuvchan: <code>S = v₀t ± at²/2</code>\n"
                    "• Burchak ostida: <code>h = v₀²sin²α/(2g)</code>, <code>S = v₀²sin(2α)/g</code>\n"
                    "• Nyuton 2-qonuni: <code>F = ma</code> | Tortishish: <code>F = Gm₁m₂/r²</code>"
                    "</blockquote>\n"
                    "💡 <i>Tezlikni km/h → m/s ga o'tkazish uchun 3,6 ga bo'ling.</i>"
                ),
                body_html=(
                    "<b>1. Ilgarilanma harakat kinematikasi va dinamikasi</b>\n\n"
                    "• O'rtacha va oniy tezlik: <code>v_o'rt = Δr/Δt</code>, <code>v = dr/dt</code>\n"
                    "• Tangensial va normal tezlanish: <code>a_τ = dv/dt</code>, <code>a_n = v²/R</code>\n"
                    "• Tekis tezlanuvchan: <code>v = v₀ + at</code>, <code>S = v₀t ± at²/2</code>\n"
                    "• Burchak ostida: <code>h_max = v₀²sin²α/(2g)</code>, <code>S = v₀²sin(2α)/g</code>\n"
                    "• Nyuton qonunlari: <code>F = ma</code>, <code>F_ish = μN</code>, <code>F = Gm₁m₂/r²</code>"
                ),
            ),
            FormulaPage(
                title="2. Qattiq jism aylanma harakati",
                image_filename="mexanika_1.png",
                caption_html=(
                    "⚙️ <b>Mexanika • 2/3: Aylanma harakat</b>\n\n"
                    "<blockquote>"
                    "📌 <b>Asosiy formulalar:</b>\n"
                    "• Bog'lanish: <code>v = ωR</code>, <code>a_τ = εR</code>, <code>a_n = ω²R</code>\n"
                    "• Inersiya: halqa <code>mR²</code>, disk <code>mR²/2</code>, shar <code>2mR²/5</code>\n"
                    "• Shteyner teoremasi: <code>I = I₀ + md²</code>\n"
                    "• Dinamika: <code>M = Iε</code>, <code>L = Iω</code>, <code>E_k = Iω²/2</code>"
                    "</blockquote>\n"
                    "💡 <i>Analogiya: m ↔ I, v ↔ ω, F ↔ M, p ↔ L.</i>"
                ),
                body_html=(
                    "<b>2. Qattiq jismning aylanma harakati</b>\n\n"
                    "• Burchak kattaliklar: <code>ω = 2π/T</code>, <code>v = ωR</code>, <code>a_τ = εR</code>, <code>a_n = ω²R</code>\n"
                    "• Inersiya momentlari: halqa <code>mR²</code>, disk <code>mR²/2</code>, shar <code>2mR²/5</code>\n"
                    "• Shteyner teoremasi: <code>I = I₀ + md²</code>\n"
                    "• Dinamika: <code>M = Iε</code>, <code>L = Iω</code>, <code>E_k = Iω²/2</code>"
                ),
            ),
            FormulaPage(
                title="3. Mexanikada saqlanish qonunlari",
                image_filename="mexanika_2.png",
                caption_html=(
                    "⚙️ <b>Mexanika • 3/3: Saqlanish qonunlari</b>\n\n"
                    "<blockquote>"
                    "📌 <b>Asosiy formulalar:</b>\n"
                    "• Impuls: <code>p = mv</code>, <code>FΔt = Δp</code>, <code>Σm_iv_i = const</code>\n"
                    "• Ish va quvvat: <code>A = FScosα</code>, <code>N = Fvcosα</code>\n"
                    "• Energiya: <code>E_k = mv²/2</code>, <code>E_p = mgh = kx²/2</code>\n"
                    "• Reaktiv kuch: <code>F_reak = v_gaz·(dm/dt)</code>"
                    "</blockquote>\n"
                    "💡 <i>Noelastik to'qnashuvda impuls saqlanadi, mexanik energiya kamayadi.</i>"
                ),
                body_html=(
                    "<b>3. Mexanikada saqlanish qonunlari</b>\n\n"
                    "• Impuls: <code>p = mv</code>, <code>FΔt = Δp</code>, <code>Σm_iv_i = const</code>\n"
                    "• Ish va quvvat: <code>A = FScosα</code>, <code>N = A/t = Fvcosα</code>\n"
                    "• Energiya: <code>E_k = mv²/2</code>, <code>E_p = mgh</code>, <code>E = E_k + E_p = const</code>\n"
                    "• Reaktiv kuch: <code>F_reak = v_gaz·(dm/dt)</code>"
                ),
            ),
        ),
    ),
    FormulaTopic(
        slug="molekulyar-fizika",
        title="Molekulyar fizika va termodinamika",
        emoji="🌡",
        pages=(
            FormulaPage(
                title="1. MKT va ideal gaz qonunlari",
                image_filename="molekulyar-fizika_0.png",
                caption_html=(
                    "🌡 <b>Molekulyar fizika • 1/3: MKT va ideal gaz</b>\n\n"
                    "<blockquote>"
                    "📌 <b>Asosiy formulalar:</b>\n"
                    "• Holat tenglamasi: <code>pV = (m/M)RT</code> (<code>R = 8,31</code>)\n"
                    "• MKT tenglamasi: <code>p = (2/3)n⟨E_k⟩ = nkT</code>\n"
                    "• Tezliklar: <code>v_kv = √(3RT/M)</code>, <code>v_eh = √(2RT/M)</code>\n"
                    "• Dalton qonuni: <code>p = p₁ + p₂ + ...</code>"
                    "</blockquote>\n"
                    "💡 <i>Haroratni Kelvinga o'tkazing: T = t(°C) + 273.</i>"
                ),
                body_html=(
                    "<b>1. MKT va ideal gaz qonunlari</b>\n\n"
                    "• Mendeleyev–Klapeyron: <code>pV = (m/M)RT</code>\n"
                    "• MKT asosiy tenglamasi: <code>p = (2/3)n⟨E_k⟩ = nkT</code>\n"
                    "• Tezliklar: <code>v_kv = √(3RT/M)</code>, <code>⟨v⟩ = √(8RT/πM)</code>\n"
                    "• Izojarayonlar: <code>pV=const</code>, <code>V/T=const</code>, <code>p/T=const</code>"
                ),
            ),
            FormulaPage(
                title="2. Termodinamika va Karno sikli",
                image_filename="molekulyar-fizika_1.png",
                caption_html=(
                    "🌡 <b>Molekulyar fizika • 2/3: Termodinamika</b>\n\n"
                    "<blockquote>"
                    "📌 <b>Asosiy formulalar:</b>\n"
                    "• Ichki energiya: <code>U = (i/2)νRT</code> (i=3, 5, 6)\n"
                    "• 1-qonun: <code>Q = ΔU + A</code> | Mayer: <code>C_p - C_v = R</code>\n"
                    "• Adiabata: <code>Q = 0</code>, <code>pV^γ = const</code>\n"
                    "• Karno FIK: <code>η = 1 - T₂/T₁</code> | Entropiya: <code>ΔS = ∫dQ/T</code>"
                    "</blockquote>\n"
                    "💡 <i>Izoxorik jarayonda A = 0, izotermik jarayonda ΔU = 0.</i>"
                ),
                body_html=(
                    "<b>2. Termodinamika va Karno sikli</b>\n\n"
                    "• Ichki energiya: <code>U = (i/2)νRT</code>\n"
                    "• 1-qonun: <code>Q = ΔU + A</code> | Mayer: <code>C_p = C_v + R</code>\n"
                    "• Karno sikli FIK: <code>η = 1 - T₂/T₁</code> | Entropiya: <code>ΔS = ∫dQ/T</code>"
                ),
            ),
            FormulaPage(
                title="3. Ko'chish hodisalari",
                image_filename="molekulyar-fizika_2.png",
                caption_html=(
                    "🌡 <b>Molekulyar fizika • 3/3: Ko'chish hodisalari</b>\n\n"
                    "<blockquote>"
                    "📌 <b>Asosiy formulalar:</b>\n"
                    "• Erkin yugurish yo'li: <code>⟨λ⟩ = 1 / (√2·πd²n)</code>\n"
                    "• To'qnashuvlar soni: <code>z = ⟨v⟩ / ⟨λ⟩</code>\n"
                    "• Diffuziya (Fik): <code>D = (1/3)⟨v⟩⟨λ⟩</code>\n"
                    "• Qovushqoqlik: <code>η = ρD</code> | Issiqlik: <code>κ = η·c_v</code>"
                    "</blockquote>\n"
                    "💡 <i>T = const da ⟨λ⟩ bosimga teskari, z esa bosimga to'g'ri proporsional.</i>"
                ),
                body_html=(
                    "<b>3. Ko'chish hodisalari</b>\n\n"
                    "• Erkin yugurish yo'li: <code>⟨λ⟩ = 1 / (√2·πd²n)</code>\n"
                    "• Diffuziya: <code>D = (1/3)⟨v⟩⟨λ⟩</code>\n"
                    "• Ichki ishqalanish: <code>η = (1/3)ρ⟨v⟩⟨λ⟩ = ρD</code>\n"
                    "• Issiqlik o'tkazuvchanlik: <code>κ = η·c_v</code>"
                ),
            ),
        ),
    ),
    FormulaTopic(
        slug="elektromagnetizm",
        title="Elektromagnetizm",
        emoji="⚡",
        pages=(
            FormulaPage(
                title="1. Elektrostatika va kondensatorlar",
                image_filename="elektromagnetizm_0.png",
                caption_html=(
                    "⚡ <b>Elektromagnetizm • 1/3: Elektrostatika</b>\n\n"
                    "<blockquote>"
                    "📌 <b>Asosiy formulalar:</b>\n"
                    "• Kulon qonuni: <code>F = k|q₁q₂|/(εr²)</code>, <code>E = k|q|/(εr²)</code>\n"
                    "• Gauss: <code>Φ_E = Σq/ε₀</code> | Tekislik: <code>E = σ/(2ε₀ε)</code>\n"
                    "• Yassi kondensator: <code>C = ε₀εS/d</code>\n"
                    "• Energiya: <code>W = CU²/2 = q²/(2C)</code>"
                    "</blockquote>\n"
                    "💡 <i>Manbadan uzilganda q = const, ulangan holatda U = const.</i>"
                ),
                body_html=(
                    "<b>1. Elektrostatika va kondensatorlar</b>\n\n"
                    "• Kulon: <code>F = k|q₁q₂|/(εr²)</code>, <code>E = k|q|/(εr²)</code>\n"
                    "• Gauss: <code>Φ_E = Σq/ε₀</code> | Potensial: <code>φ = kq/(εr)</code>\n"
                    "• Sig'im: <code>C = ε₀εS/d</code>, <code>W = CU²/2 = q²/(2C)</code>"
                ),
            ),
            FormulaPage(
                title="2. O'zgarmas elektr toki",
                image_filename="elektromagnetizm_1.png",
                caption_html=(
                    "⚡ <b>Elektromagnetizm • 2/3: O'zgarmas tok</b>\n\n"
                    "<blockquote>"
                    "📌 <b>Asosiy formulalar:</b>\n"
                    "• Tok kuchi: <code>I = dq/dt</code> | Qarshilik: <code>R = ρl/S</code>\n"
                    "• Om qonuni: <code>I = U/R</code>, <code>j = γE</code>, <code>I = ε/(R+r)</code>\n"
                    "• Kirxgof: <code>ΣI_i = 0</code>, <code>ΣI_iR_i = Σε_k</code>\n"
                    "• Joul–Lens: <code>Q = I²Rt</code>, <code>P = UI = U²/R</code>"
                    "</blockquote>\n"
                    "💡 <i>Ampermetrga shunt parallel, voltmetrga qo'shimcha qarshilik ketma-ket ulanadi.</i>"
                ),
                body_html=(
                    "<b>2. O'zgarmas elektr toki</b>\n\n"
                    "• Qarshilik: <code>R = ρl/S</code> | Tok zichligi: <code>j = I/S = γE</code>\n"
                    "• Om qonuni: <code>I = U/R</code>, <code>I = ε/(R+r)</code>\n"
                    "• Kirxgof qoidalari va Joul–Lens: <code>Q = I²Rt</code>"
                ),
            ),
            FormulaPage(
                title="3. Magnit maydon va induksiya",
                image_filename="elektromagnetizm_2.png",
                caption_html=(
                    "⚡ <b>Elektromagnetizm • 3/3: Magnit va induksiya</b>\n\n"
                    "<blockquote>"
                    "📌 <b>Asosiy formulalar:</b>\n"
                    "• Magnit induksiya: <code>B = μ₀I/(2πr)</code>, solenoid <code>B = μ₀μnI</code>\n"
                    "• Amper / Lorens: <code>F_A = IBl·sinα</code>, <code>F_L = qvB·sinα</code>\n"
                    "• Faradey–Lents: <code>ε_i = -dΦ/dt</code>, <code>q = |ΔΦ|/R</code>\n"
                    "• O'zinduksiya: <code>ε_s = -L(dI/dt)</code>, <code>W = LI²/2</code>"
                    "</blockquote>\n"
                    "💡 <i>Lorens kuchi tezlikka tik bo'lgani uchun ish bajarmaydi.</i>"
                ),
                body_html=(
                    "<b>3. Magnit maydon va elektromagnit induksiya</b>\n\n"
                    "• To'g'ri tok: <code>B = μ₀I/(2πr)</code> | Solenoid: <code>B = μ₀μnI</code>\n"
                    "• Amper: <code>F = IBl·sinα</code> | Lorens: <code>F = qvB·sinα</code>\n"
                    "• Induksiya: <code>ε_i = -dΦ/dt</code>, <code>ε_s = -L(dI/dt)</code>, <code>W = LI²/2</code>"
                ),
            ),
        ),
    ),
    FormulaTopic(
        slug="tebranishlar-va-tolqinlar",
        title="Tebranishlar va to'lqinlar",
        emoji="〰️",
        pages=(
            FormulaPage(
                title="1. Garmonik tebranishlar",
                image_filename="tebranishlar-va-tolqinlar_0.png",
                caption_html=(
                    "〰️ <b>Tebranishlar • 1/3: Garmonik tebranishlar</b>\n\n"
                    "<blockquote>"
                    "📌 <b>Asosiy formulalar:</b>\n"
                    "• Siljish: <code>x = A·cos(ωt + φ₀)</code>, <code>ω = 2π/T</code>\n"
                    "• Maksimal qiymatlar: <code>v_max = ωA</code>, <code>a_max = ω²A</code>\n"
                    "• Mayatniklar: <code>T = 2π√(l/g)</code>, <code>T = 2π√(m/k)</code>\n"
                    "• Energiya: <code>E = kA²/2 = mω²A²/2</code>"
                    "</blockquote>\n"
                    "💡 <i>Perpendikulyar tebranishlarda A₁=A₂ va Δφ=π/2 bo'lsa aylana hosil bo'ladi.</i>"
                ),
                body_html=(
                    "<b>1. Garmonik tebranishlar</b>\n\n"
                    "• <code>x = A·cos(ωt + φ₀)</code>, <code>v_max = ωA</code>, <code>a_max = ω²A</code>\n"
                    "• Mayatniklar: <code>T = 2π√(l/g)</code>, <code>T = 2π√(m/k)</code>\n"
                    "• Energiya: <code>E = kA²/2 = mω²A²/2</code>"
                ),
            ),
            FormulaPage(
                title="2. So'nuvchi va EM tebranishlar",
                image_filename="tebranishlar-va-tolqinlar_1.png",
                caption_html=(
                    "〰️ <b>Tebranishlar • 2/3: So'nuvchi va EM</b>\n\n"
                    "<blockquote>"
                    "📌 <b>Asosiy formulalar:</b>\n"
                    "• So'nish: <code>A(t) = A₀e^(-δt)</code>, <code>δ = r/(2m)</code>\n"
                    "• Dekrement va asillik: <code>θ = δT</code>, <code>Q = π/θ</code>\n"
                    "• Tomson formulasi: <code>T = 2π√(LC)</code>, <code>ω₀ = 1/√(LC)</code>\n"
                    "• Kontur energiyasi: <code>CU₀²/2 = LI₀²/2</code>"
                    "</blockquote>\n"
                    "💡 <i>Amplituda t₁ da k marta kamaysa, n·t₁ da kⁿ marta kamayadi.</i>"
                ),
                body_html=(
                    "<b>2. So'nuvchi, majburiy va EM tebranishlar</b>\n\n"
                    "• So'nish: <code>A(t) = A₀e^(-δt)</code>, <code>θ = δT</code>, <code>Q = π/θ</code>\n"
                    "• Tomson: <code>T = 2π√(LC)</code>, <code>CU₀²/2 = LI₀²/2</code>"
                ),
            ),
            FormulaPage(
                title="3. Mexanik va elektromagnit to'lqinlar",
                image_filename="tebranishlar-va-tolqinlar_2.png",
                caption_html=(
                    "〰️ <b>Tebranishlar • 3/3: To'lqinlar</b>\n\n"
                    "<blockquote>"
                    "📌 <b>Asosiy formulalar:</b>\n"
                    "• To'lqin uzunligi: <code>λ = vT = v/ν</code>, <code>k = 2π/λ</code>\n"
                    "• Chopar to'lqin: <code>ξ = A·cos(ωt - kx)</code>, <code>v = ω/k</code>\n"
                    "• Fazalar farqi: <code>Δφ = 2π·Δx/λ</code>\n"
                    "• EM to'lqin: <code>c = 1/√(ε₀μ₀) ≈ 3·10⁸ m/s</code>"
                    "</blockquote>\n"
                    "💡 <i>Turg'un to'lqinda qo'shni tugunlar orasidagi masofa λ/2 ga teng.</i>"
                ),
                body_html=(
                    "<b>3. Mexanik va elektromagnit to'lqinlar</b>\n\n"
                    "• <code>λ = vT = v/ν</code>, <code>ξ = A·cos(ωt - kx)</code>, <code>Δφ = 2πΔx/λ</code>\n"
                    "• Turg'un to'lqin: qo'shni tugunlar oralig'i <code>λ/2</code>\n"
                    "• EM to'lqin: <code>c = 1/√(ε₀μ₀)</code>, Umov–Poynting <code>S = [E × H]</code>"
                ),
            ),
        ),
    ),
)

FORMULA_TOPICS_BY_SLUG: dict[str, FormulaTopic] = {
    t.slug: t for t in FORMULA_TOPICS
}
