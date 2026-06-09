import pandas as pd
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import matplotlib.gridspec as gridspec
from datetime import datetime, timedelta

np.random.seed(42)
n = 500

plants = ['Turin', 'Milan', 'Naples', 'Rome']
models = ['Fiat 500', 'Alfa Romeo Giulia', 'Jeep Renegade', 'Lancia Ypsilon']
shifts = ['Morning', 'Afternoon', 'Night']

dates = [datetime(2023, 1, 1) + timedelta(days=i % 365) for i in range(n)]

df = pd.DataFrame({
    'date': dates,
    'plant': np.random.choice(plants, n),
    'model': np.random.choice(models, n),
    'shift': np.random.choice(shifts, n),
    'units_produced': np.random.randint(80, 200, n),
    'defect_rate': np.round(np.random.uniform(0.01, 0.08, n), 3),
    'downtime_hours': np.round(np.random.uniform(0, 4, n), 1),
    'supplier_delay_days': np.random.randint(0, 6, n),
})

df['units_defective'] = (df['units_produced'] * df['defect_rate']).astype(int)
df['units_good'] = df['units_produced'] - df['units_defective']
df['month'] = pd.to_datetime(df['date']).dt.month

print("=" * 50)
print("AUTOMOTIVE PRODUCTION KPI SUMMARY")
print("=" * 50)
print(f"Total Units Produced:     {df['units_produced'].sum():,}")
print(f"Total Good Units:         {df['units_good'].sum():,}")
print(f"Overall Defect Rate:      {df['defect_rate'].mean()*100:.2f}%")
print(f"Avg Downtime per Shift:   {df['downtime_hours'].mean():.2f} hrs")
print(f"Avg Supplier Delay:       {df['supplier_delay_days'].mean():.1f} days")

plant_perf = df.groupby('plant').agg(
    total_units=('units_produced', 'sum'),
    avg_defect_rate=('defect_rate', 'mean'),
    avg_downtime=('downtime_hours', 'mean'),
    avg_supplier_delay=('supplier_delay_days', 'mean')
).round(3)
print("\nPlant Performance:")
print(plant_perf)

fig = plt.figure(figsize=(14, 10))
fig.suptitle('Automotive Production Analysis - Stellantis Plants (2023)',
             fontsize=14, fontweight='bold', y=0.98)
gs = gridspec.GridSpec(2, 2, figure=fig, hspace=0.4, wspace=0.35)

ax1 = fig.add_subplot(gs[0, 0])
plant_units = df.groupby('plant')['units_produced'].sum().sort_values(ascending=False)
bars = ax1.bar(plant_units.index, plant_units.values, color=['#1f4e79','#2e75b6','#9dc3e6','#bdd7ee'])
ax1.set_title('Total Units Produced by Plant', fontweight='bold')
ax1.set_ylabel('Units')
for bar, val in zip(bars, plant_units.values):
    ax1.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 100,
             f'{val:,}', ha='center', va='bottom', fontsize=9)

ax2 = fig.add_subplot(gs[0, 1])
model_defect = df.groupby('model')['defect_rate'].mean().sort_values(ascending=False)
colors = ['#c00000' if v > 0.045 else '#e36c0a' if v > 0.035 else '#375623'
          for v in model_defect.values]
ax2.barh(model_defect.index, model_defect.values * 100, color=colors)
ax2.set_title('Average Defect Rate by Model (%)', fontweight='bold')
ax2.set_xlabel('Defect Rate (%)')
ax2.axvline(x=model_defect.mean() * 100, color='black', linestyle='--',
            linewidth=1, label=f'Avg: {model_defect.mean()*100:.2f}%')
ax2.legend(fontsize=8)

ax3 = fig.add_subplot(gs[1, 0])
monthly = df.groupby('month')['units_produced'].sum()
ax3.plot(monthly.index, monthly.values, marker='o', color='#1f4e79', linewidth=2)
ax3.fill_between(monthly.index, monthly.values, alpha=0.15, color='#1f4e79')
ax3.set_title('Monthly Production Trend', fontweight='bold')
ax3.set_xlabel('Month')
ax3.set_ylabel('Units')
ax3.set_xticks(range(1, 13))
ax3.set_xticklabels(['Jan','Feb','Mar','Apr','May','Jun',
                     'Jul','Aug','Sep','Oct','Nov','Dec'], fontsize=8)

ax4 = fig.add_subplot(gs[1, 1])
for plant, color in zip(plants, ['#1f4e79','#c00000','#375623','#e36c0a']):
    subset = df[df['plant'] == plant]
    ax4.scatter(subset['downtime_hours'], subset['defect_rate'] * 100,
                alpha=0.4, label=plant, color=color, s=20)
ax4.set_title('Downtime vs Defect Rate by Plant', fontweight='bold')
ax4.set_xlabel('Downtime (hrs)')
ax4.set_ylabel('Defect Rate (%)')
ax4.legend(fontsize=8)

plt.savefig('production_analysis.png', dpi=150, bbox_inches='tight')
print("\nChart saved as production_analysis.png")