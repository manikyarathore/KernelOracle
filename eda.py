"""
KernelOracle - Exploratory Data Analysis
New Dataset: 164 unique tasks, 1,323,817 scheduling transitions, 120 seconds
"""

import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import seaborn as sns
import warnings
import os
warnings.filterwarnings('ignore')

# ── Styling ───────────────────────────────────────────────────────────────────
sns.set_theme(style="darkgrid")
plt.rcParams.update({'font.size': 11, 'figure.dpi': 150})

CSV_PATH = "./data/scheduling_data_out_ab_nginx.csv"
OUT_DIR  = "./eda_outputs/"
os.makedirs(OUT_DIR, exist_ok=True)

# ── Load ──────────────────────────────────────────────────────────────────────
print("Loading data...")
df = pd.read_csv(CSV_PATH)
print(f"  Rows: {len(df):,}  |  Columns: {list(df.columns)}")

# Normalize column names — handle both old format (time/name) and new format (timestamp/task_name)
col_map = {}
for c in df.columns:
    if c in ('timestamp',):   col_map[c] = 'time'
    if c in ('task_name',):   col_map[c] = 'name'
    if c in ('time_delta_ms',): col_map[c] = 'delta_ms'
df = df.rename(columns=col_map)

# If old format had task_code, add a dummy one; if new format, create from name
if 'task_code' not in df.columns:
    task_list = df['name'].unique().tolist()
    task_to_code = {t: i for i, t in enumerate(task_list)}
    df['task_code'] = df['name'].map(task_to_code)

print(f"  Columns after normalizing: {list(df.columns)}")

# ══════════════════════════════════════════════════════════════════════════════
# FIGURE 1 — Dataset Overview Summary Card
# ══════════════════════════════════════════════════════════════════════════════
print("\n[1/7] Summary card...")

duration     = df['time'].max() - df['time'].min()
unique_tasks = df['name'].nunique()
top_task     = df['name'].value_counts().index[0]
top_pct      = df['name'].value_counts().iloc[0] / len(df) * 100

fig, ax = plt.subplots(figsize=(12, 4))
ax.axis('off')
stats = [
    ("Total Scheduling Events",  f"{len(df):,}"),
    ("Capture Duration",          f"{duration:.2f} seconds"),
    ("Unique Task Names",         f"{unique_tasks}  (vs 28 in paper)"),
    ("Unique PIDs",               f"{df['pid'].nunique():,}"),
    ("Most Scheduled Task",       f"{top_task}  ({top_pct:.1f}%)"),
    ("Avg Events / Second",       f"{len(df)/duration:.0f}"),
    ("Time Range",                f"{df['time'].min():.2f}s → {df['time'].max():.2f}s"),
    ("Paper Events (benchmark)",  "422,084  ← we beat this by 3.1x"),
]
cell_text  = [[k, v] for k, v in stats]
table = ax.table(cellText=cell_text, colLabels=["Metric", "Value"],
                 cellLoc='left', loc='center', colWidths=[0.4, 0.5])
table.auto_set_font_size(False)
table.set_fontsize(12)
table.scale(1, 2.2)
for (r, c), cell in table.get_celld().items():
    if r == 0:
        cell.set_facecolor('#2d6a4f')
        cell.set_text_props(color='white', fontweight='bold')
    elif r % 2 == 0:
        cell.set_facecolor('#d8f3dc')
    else:
        cell.set_facecolor('#f8f9fa')
    cell.set_edgecolor('#adb5bd')

plt.title("KernelOracle — New Dataset Summary\n(1.3M events, 164 tasks, 120s vs Paper's 422K events, 28 tasks, 50s)",
          fontsize=14, fontweight='bold', pad=12)
plt.tight_layout()
plt.savefig(OUT_DIR + "fig1_summary_card.png", bbox_inches='tight')
plt.close()
print("   Saved fig1_summary_card.png")

# ══════════════════════════════════════════════════════════════════════════════
# FIGURE 2 — Task Frequency
# ══════════════════════════════════════════════════════════════════════════════
print("[2/7] Task frequency chart...")

counts = df['name'].value_counts()
top20  = counts.head(20)

fig, axes = plt.subplots(1, 2, figsize=(18, 7))

colors = sns.color_palette("viridis", len(top20))
bars = axes[0].barh(top20.index[::-1], top20.values[::-1], color=colors[::-1], edgecolor='white', linewidth=0.5)
axes[0].set_xlabel("Number of Schedules", fontsize=12)
axes[0].set_title(f"Top 20 Most Scheduled Tasks\n(New Dataset — {unique_tasks} Unique Tasks)", fontsize=13, fontweight='bold')
for bar, val in zip(bars, top20.values[::-1]):
    axes[0].text(bar.get_width() + 500, bar.get_y() + bar.get_height()/2,
                 f'{val:,}', va='center', fontsize=9)
axes[0].set_xlim(0, top20.max() * 1.15)

def categorize(name):
    if 'swapper' in name: return 'Idle (swapper)'
    if any(x in name for x in ['chrome', 'Chrome', 'Compositor', 'VizCompositor',
                                 'ThreadPool', 'AudioOutput']): return 'Chrome Browser'
    if any(x in name for x in ['gnome', 'GNOME', 'KMS', 'gdbus', 'dconf']): return 'GNOME Desktop'
    if name.startswith('kworker') or name.startswith('irq') or name.startswith('migration') \
       or name in ['rcu_preempt', 'rcu_sched', 'ksoftirqd/0', 'ksoftirqd/1',
                   'ksoftirqd/2', 'ksoftirqd/3']: return 'Kernel Threads'
    if name in ['nginx', 'ab', 'perf', 'perf-exec', 'stress']: return 'Experiment (nginx/ab/stress)'
    return 'Other'

df['category'] = df['name'].apply(categorize)
cat_counts = df['category'].value_counts()
cat_colors = ['#2d6a4f','#40916c','#52b788','#74c69d','#95d5b2','#b7e4c7']
wedges, texts, autotexts = axes[1].pie(
    cat_counts.values, labels=cat_counts.index,
    autopct='%1.1f%%', colors=cat_colors[:len(cat_counts)],
    startangle=140, pctdistance=0.75,
    wedgeprops=dict(edgecolor='white', linewidth=2))
for t in autotexts: t.set_fontsize(10)
axes[1].set_title("Task Category Breakdown\n(by scheduling share)", fontsize=13, fontweight='bold')

plt.suptitle("Scheduling Frequency Analysis — KernelOracle New Dataset", fontsize=14, fontweight='bold', y=1.01)
plt.tight_layout()
plt.savefig(OUT_DIR + "fig2_task_frequency.png", bbox_inches='tight')
plt.close()
print("   Saved fig2_task_frequency.png")

# ══════════════════════════════════════════════════════════════════════════════
# FIGURE 3 — Time Interval Analysis
# ══════════════════════════════════════════════════════════════════════════════
print("[3/7] Time interval analysis...")

time_diffs = np.diff(df['time'].values)
anomaly_idx = time_diffs.argmax()
anomaly_val = time_diffs[anomaly_idx]
time_diffs_clean = np.delete(time_diffs, anomaly_idx)

fig, axes = plt.subplots(2, 2, figsize=(16, 10))

axes[0,0].plot(time_diffs[:3000], color='#40916c', linewidth=0.5, alpha=0.8)
axes[0,0].set_title("Raw Time Differences (first 3000)", fontweight='bold')
axes[0,0].set_xlabel("Schedule Event Index"); axes[0,0].set_ylabel("Δt (seconds)")

axes[0,1].plot(time_diffs, color='#40916c', linewidth=0.3, alpha=0.6)
axes[0,1].scatter([anomaly_idx], [anomaly_val], color='red', zorder=5, s=80, label=f'Anomaly: {anomaly_val:.4f}s')
axes[0,1].set_title("Full Time Differences — Anomaly Detection", fontweight='bold')
axes[0,1].set_xlabel("Schedule Event Index"); axes[0,1].set_ylabel("Δt (seconds)")
axes[0,1].legend(fontsize=10)

axes[1,0].hist(time_diffs_clean, bins=200, color='#52b788', edgecolor='none', alpha=0.85)
axes[1,0].set_title("Distribution of Time Gaps (anomaly removed)", fontweight='bold')
axes[1,0].set_xlabel("Δt (seconds)"); axes[1,0].set_ylabel("Frequency")
axes[1,0].axvline(np.mean(time_diffs_clean), color='red', linestyle='--', label=f'Mean: {np.mean(time_diffs_clean)*1000:.3f} ms')
axes[1,0].axvline(np.median(time_diffs_clean), color='orange', linestyle='--', label=f'Median: {np.median(time_diffs_clean)*1000:.3f} ms')
axes[1,0].legend()

mn, mx = time_diffs_clean.min(), time_diffs_clean.max()
normalized = (time_diffs_clean - mn) / (mx - mn)
axes[1,1].plot(normalized[:3000], color='#2d6a4f', linewidth=0.5, alpha=0.8)
axes[1,1].set_title("Normalized Time Differences (model input, first 3000)", fontweight='bold')
axes[1,1].set_xlabel("Schedule Event Index"); axes[1,1].set_ylabel("Normalized Δt")

plt.suptitle("Time Interval Analysis — Data Preprocessing Pipeline", fontsize=14, fontweight='bold')
plt.tight_layout()
plt.savefig(OUT_DIR + "fig3_time_intervals.png", bbox_inches='tight')
plt.close()
print("   Saved fig3_time_intervals.png")

# ══════════════════════════════════════════════════════════════════════════════
# FIGURE 4 — Task Transition Heatmap
# ══════════════════════════════════════════════════════════════════════════════
print("[4/7] Task transition heatmap...")

top15_names = df['name'].value_counts().head(15).index.tolist()
df_top = df[df['name'].isin(top15_names)].copy()
df_top['next_name'] = df_top['name'].shift(-1)
df_top = df_top[df_top['next_name'].isin(top15_names)]

transition_matrix = pd.crosstab(df_top['name'], df_top['next_name'])
transition_matrix_pct = transition_matrix.div(transition_matrix.sum(axis=1), axis=0) * 100

fig, ax = plt.subplots(figsize=(14, 11))
sns.heatmap(transition_matrix_pct, annot=True, fmt='.1f', cmap='YlOrRd',
            linewidths=0.3, linecolor='white', ax=ax,
            cbar_kws={'label': 'Transition Probability (%)'})
ax.set_title("Task Transition Probability Matrix\n(Top 15 Tasks — What follows what?)",
             fontsize=14, fontweight='bold', pad=15)
ax.set_xlabel("Next Scheduled Task", fontsize=12)
ax.set_ylabel("Current Task", fontsize=12)
plt.xticks(rotation=35, ha='right', fontsize=9)
plt.yticks(rotation=0, fontsize=9)
plt.tight_layout()
plt.savefig(OUT_DIR + "fig4_transition_heatmap.png", bbox_inches='tight')
plt.close()
print("   Saved fig4_transition_heatmap.png")

# ══════════════════════════════════════════════════════════════════════════════
# FIGURE 5 — Temporal Activity Pattern
# ══════════════════════════════════════════════════════════════════════════════
print("[5/7] Temporal activity pattern...")

fig, axes = plt.subplots(3, 1, figsize=(18, 12), sharex=True)

time_bins = np.linspace(df['time'].min(), df['time'].max(), 300)
df['time_bin'] = pd.cut(df['time'], bins=time_bins, labels=False)

rate = df.groupby('time_bin').size()
axes[0].fill_between(range(len(rate)), rate.values, alpha=0.7, color='#52b788')
axes[0].set_ylabel("Events / bin", fontsize=11)
axes[0].set_title("Overall Scheduling Rate Over Time", fontweight='bold')

chrome_df   = df[df['category'] == 'Chrome Browser']
chrome_rate = chrome_df.groupby('time_bin').size().reindex(range(len(rate)), fill_value=0)
axes[1].fill_between(range(len(chrome_rate)), chrome_rate.values, alpha=0.7, color='#f4a261')
axes[1].set_ylabel("Chrome Events / bin", fontsize=11)
axes[1].set_title("Chrome Browser Scheduling Activity Over Time", fontweight='bold')

kernel_df   = df[df['category'] == 'Kernel Threads']
kernel_rate = kernel_df.groupby('time_bin').size().reindex(range(len(rate)), fill_value=0)
axes[2].fill_between(range(len(kernel_rate)), kernel_rate.values, alpha=0.7, color='#e76f51')
axes[2].set_ylabel("Kernel Events / bin", fontsize=11)
axes[2].set_xlabel("Time (bins of ~0.4s)", fontsize=11)
axes[2].set_title("Kernel Thread Activity Over Time", fontweight='bold')

plt.suptitle(f"Temporal Activity Patterns — {duration:.0f}-Second Capture Window", fontsize=14, fontweight='bold')
plt.tight_layout()
plt.savefig(OUT_DIR + "fig5_temporal_activity.png", bbox_inches='tight')
plt.close()
print("   Saved fig5_temporal_activity.png")

# ══════════════════════════════════════════════════════════════════════════════
# FIGURE 6 — Paper vs New Dataset Comparison
# ══════════════════════════════════════════════════════════════════════════════
print("[6/7] Paper vs new dataset comparison...")

fig, axes = plt.subplots(1, 3, figsize=(18, 6))

categories   = ['Paper\n(VM, nginx+ab)', 'New Dataset\n(Full Desktop)']
task_counts  = [28, unique_tasks]
event_counts = [422084, len(df)]
colors_comp  = ['#74c69d', '#2d6a4f']

axes[0].bar(categories, task_counts, color=colors_comp, edgecolor='white', linewidth=1.5, width=0.5)
axes[0].set_title("Unique Task Names", fontweight='bold', fontsize=13)
axes[0].set_ylabel("Count")
for i, v in enumerate(task_counts):
    axes[0].text(i, v + 1, f'{v}', ha='center', fontweight='bold', fontsize=13)
axes[0].set_ylim(0, unique_tasks * 1.15)

axes[1].bar(categories, event_counts, color=colors_comp, edgecolor='white', linewidth=1.5, width=0.5)
axes[1].set_title("Total Scheduling Events", fontweight='bold', fontsize=13)
axes[1].set_ylabel("Count")
for i, v in enumerate(event_counts):
    axes[1].text(i, v + 10000, f'{v:,}', ha='center', fontweight='bold', fontsize=11)
axes[1].set_ylim(0, len(df) * 1.12)

paper_top5_pct = 85
new_top5_pct   = df['name'].value_counts().head(5).sum() / len(df) * 100
top5_pcts      = [paper_top5_pct, new_top5_pct]
axes[2].bar(categories, top5_pcts, color=colors_comp, edgecolor='white', linewidth=1.5, width=0.5)
axes[2].set_title("Top-5 Tasks' Share of\nAll Scheduling Events (%)", fontweight='bold', fontsize=13)
axes[2].set_ylabel("Percentage (%)")
for i, v in enumerate(top5_pcts):
    axes[2].text(i, v + 0.5, f'{v:.1f}%', ha='center', fontweight='bold', fontsize=13)
axes[2].set_ylim(0, 100)

plt.suptitle("Paper Dataset vs New Richer Dataset — Key Differences",
             fontsize=14, fontweight='bold')
plt.tight_layout()
plt.savefig(OUT_DIR + "fig6_paper_vs_new.png", bbox_inches='tight')
plt.close()
print("   Saved fig6_paper_vs_new.png")

# ══════════════════════════════════════════════════════════════════════════════
# FIGURE 7 — Per-Task Time Statistics
# ══════════════════════════════════════════════════════════════════════════════
print("[7/7] Per-task time-gap statistics...")

df_stat = df.copy()
df_stat['delta_t'] = df_stat['time'].diff().abs()
df_stat = df_stat[df_stat['delta_t'] < 1.0]
top10    = df['name'].value_counts().head(10).index.tolist()
df_top10 = df_stat[df_stat['name'].isin(top10)]

fig, ax = plt.subplots(figsize=(16, 7))
sns.boxplot(data=df_top10, x='name', y='delta_t', order=top10,
            palette='viridis', ax=ax, width=0.55,
            flierprops=dict(marker='o', markersize=1.5, alpha=0.3))
ax.set_yscale('log')
ax.set_title("Time Gap (Δt) Distribution per Task — Top 10\n(log scale, anomaly removed)",
             fontsize=14, fontweight='bold')
ax.set_xlabel("Task Name", fontsize=12)
ax.set_ylabel("Time Between Schedules (s, log scale)", fontsize=12)
plt.xticks(rotation=25, ha='right')
plt.tight_layout()
plt.savefig(OUT_DIR + "fig7_per_task_time_stats.png", bbox_inches='tight')
plt.close()
print("   Saved fig7_per_task_time_stats.png")

# ── Print text summary ────────────────────────────────────────────────────────
print("\n" + "="*60)
print("DATASET STATISTICS SUMMARY")
print("="*60)
print(f"Total rows:            {len(df):,}")
print(f"Duration:              {duration:.3f} seconds")
print(f"Events per second:     {len(df)/duration:.1f}")
print(f"Unique task names:     {unique_tasks}  (paper had 28)")
print(f"Unique PIDs:           {df['pid'].nunique()}")
print(f"Anomaly removed:       1 event with Δt = {anomaly_val:.5f}s")
print(f"\nTime diff stats (after anomaly removal):")
print(f"  Min:    {time_diffs_clean.min()*1000:.4f} ms")
print(f"  Max:    {time_diffs_clean.max()*1000:.4f} ms")
print(f"  Mean:   {time_diffs_clean.mean()*1000:.4f} ms")
print(f"  Median: {np.median(time_diffs_clean)*1000:.4f} ms")
print(f"  Std:    {time_diffs_clean.std()*1000:.4f} ms")
print(f"\nAll 7 figures saved to ./eda_outputs/")
print("="*60)
