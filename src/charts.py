"""Qrafiklərin hazırlanması (Matplotlib)."""
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

from src.config import OUT_DIR

BLUE, GREY, RED = "#1f5fa8", "#8a94a0", "#c0392b"
SHORT = {"ITK": "İnf. tex. və kibertəh.", "ENE": "Energetika", "MEX": "Mexanika", "INS": "İnşaat",
         "IQT": "İqtisadiyyat", "KIM": "Kimya və ekologiya"}
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 10, "axes.spines.top": False,
                     "axes.spines.right": False, "axes.titleweight": "bold", "axes.titlesize": 12,
                     "axes.titlelocation": "left", "figure.dpi": 100, "savefig.dpi": 170})


def save(fig, name):
    fig.tight_layout()
    fig.savefig(OUT_DIR / "figures" / name)
    plt.close(fig)


def make_all(df, gpa):
    (OUT_DIR / "figures").mkdir(parents=True, exist_ok=True)
    df = df.assign(fac=df["faculty_code"].map(SHORT))

    x = df["total_score"].to_numpy()
    fig, ax = plt.subplots(figsize=(7.5, 3.9))
    ax.hist(x, bins=np.arange(0, 104, 4), color=BLUE, edgecolor="white")
    ax.axvline(51, color=RED, ls="--"); ax.text(50, ax.get_ylim()[1] * .92, "Keçid həddi: 51", color=RED, ha="right")
    ax.axvline(x.mean(), color="black", lw=1)
    ax.text(x.mean() - 1, ax.get_ylim()[1] * 1.0, f"Orta: {x.mean():.1f}", ha="right")
    ax.set(title="Yekun balların paylanması", xlabel="Yekun bal", ylabel="Qiymət sayı", xlim=(10, 100))
    save(fig, "01_paylanma.png")

    m = df.groupby("fac")["total_score"].mean().sort_values()
    fig, ax = plt.subplots(figsize=(7.5, 3.6))
    ax.barh(m.index, m, color=BLUE, height=.62)
    for i, v in enumerate(m):
        ax.text(1.5, i, f"{v:.2f}", va="center", ha="left", color="white", fontweight="bold")
    ax.axvline(x.mean(), color=GREY, ls="--", lw=1)
    ax.text(x.mean(), 5.55, f"Universitet üzrə: {x.mean():.2f}", color="#555", ha="center", fontsize=9)
    ax.set(title="Fakültələr üzrə orta yekun bal\n", xlabel="Orta bal", xlim=(0, 100))
    save(fig, "02_fakulteler.png")

    p = df.pivot_table(index="fac", columns="study_year", values="total_score", aggfunc="mean").loc[m.index[::-1]]
    fig, ax = plt.subplots(figsize=(7.5, 3.9))
    im = ax.imshow(p, cmap="Blues", aspect="auto")
    ax.set_xticks(range(p.shape[1]), [f"{c}-ci kurs" if c in (1, 2) else f"{c}-cü kurs" for c in p.columns])
    ax.set_yticks(range(len(p)), p.index)
    mid = (p.values.max() + p.values.min()) / 2
    for (i, j), v in np.ndenumerate(p.values):
        ax.text(j, i, f"{v:.1f}", ha="center", va="center", color="white" if v > mid else "black")
    ax.spines[:].set_visible(False); ax.tick_params(length=0)
    fig.colorbar(im, ax=ax, label="Orta bal")
    ax.set_title("Fakültə və kurs üzrə orta bal (pivot cədvəl)")
    save(fig, "03_istilik_xeritesi.png")

    pct = df.pivot_table(index="fac", columns="letter", values="student_id", aggfunc="count", fill_value=0)
    pct = pct.div(pct.sum(axis=1), axis=0).mul(100).loc[m.index]
    fig, ax = plt.subplots(figsize=(7.5, 4.1))
    left = np.zeros(len(pct))
    for c, col in zip("ABCDEF", ["#08306b", "#2171b5", "#6baed6", "#bdd7e7", "#fdd0a2", RED]):
        ax.barh(pct.index, pct[c], left=left, color=col, label=c, height=.66, edgecolor="white")
        for i, v in enumerate(pct[c]):
            if v >= 5:
                ax.text(left[i] + v / 2, i, f"{v:.0f}", ha="center", va="center", fontsize=8.5,
                        color="white" if c in "ABF" else "black")
        left += pct[c].to_numpy()
    ax.legend(ncols=6, loc="upper center", bbox_to_anchor=(.5, -.16), frameon=False)
    ax.set(title="Hərf qiymətlərinin fakültələr üzrə payı, %", xlim=(0, 100))
    save(fig, "04_herf_qiymetleri.png")

    a, y = df["absence_pct"].to_numpy(), x
    k, b = np.polyfit(a, y, 1)
    r = np.corrcoef(a, y)[0, 1]
    fig, ax = plt.subplots(figsize=(7.5, 4))
    hb = ax.hexbin(a, y, gridsize=34, cmap="Blues", mincnt=1, bins="log")
    xs = np.array([0, 25])
    ax.plot(xs, k * xs + b, color=RED, lw=2)
    ax.text(24.8, k * 25 + b + 4, f"y = {b:.1f} − {abs(k):.2f}x,  r = {r:.2f}".replace("-", "−"), color=RED, ha="right",
            bbox={"fc": "white", "ec": "none", "alpha": .85})
    fig.colorbar(hb, ax=ax, label="Qiymət sayı (loqarifmik)")
    ax.set(title="Qaib faizi ilə yekun balın əlaqəsi", xlabel="Qaib, %", ylabel="Yekun bal")
    save(fig, "05_qaib_bal.png")

    t = df.pivot_table(index="academic_year", columns="fac", values="total_score", aggfunc="mean")
    fig, ax = plt.subplots(figsize=(7.5, 4.1))
    # Üst-üstə düşən adları ayırmaq üçün etiketlər ən azı 0.75 bal aralı yerləşdirilir
    ends = t.iloc[-1].sort_values(); pos, last = {}, -1e9
    for name, v in ends.items():
        last = max(v, last + .75); pos[name] = last
    colors = dict(zip(m.index[::-1], ["#1f5fa8", "#2a9d8f", "#8e6bbf", "#e08e0b", "#7a7a7a", RED]))
    for name in t.columns:
        ax.plot(t.index, t[name], marker="o", color=colors[name], lw=2)
        ax.text(3.08, pos[name], name, color=colors[name], va="center", fontsize=9)
    ax.set(title="Tədris illəri üzrə orta balın dinamikası", ylabel="Orta bal", xlim=(-.1, 4.1))
    ax.grid(axis="y", alpha=.3)
    save(fig, "06_dinamika.png")
    print("Qrafiklər: 6 PNG outputs/figures/ qovluğunda")
