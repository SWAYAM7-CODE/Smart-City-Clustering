from pathlib import Path
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
from reportlab.lib import colors

def generate(path, stats, summary, cluster_meta):
    doc = SimpleDocTemplate(str(path), pagesize=A4); styles = getSampleStyleSheet(); story=[]
    def section(title, text):
        story.extend([Paragraph(title, styles["Heading2"]), Paragraph(text, styles["BodyText"]), Spacer(1, 10)])
    story.append(Paragraph("Smart City Clustering Analysis", styles["Title"])); story.append(Spacer(1, 14))
    section("Abstract", "This report analyses smart-city area indicators using data preparation and K-Means clustering.")
    section("Dataset", f"Records: {stats['total_records']}. Areas: {stats['total_areas']}. Average traffic density: {stats['avg_traffic']}.")
    section("Preprocessing", f"Original rows: {summary.get('original_rows', 0)}; cleaned rows: {summary.get('cleaned_rows', 0)}; duplicates removed: {summary.get('duplicates_removed', 0)}; missing values detected/handled: {summary.get('missing_total_detected', 0)}/{summary.get('missing_total_handled', 0)}; outliers detected/capped: {summary.get('outliers_detected', 0)}/{summary.get('outliers_capped', 0)}. {summary.get('outlier_treatment', '')}")
    section("Clustering methodology", f"K-Means on standardized traffic, air quality, water, electricity, population and waste features. Number of clusters: {len(cluster_meta.get('centroids', []))}. Silhouette score: {cluster_meta.get('silhouette_score', 'not available')}.")
    centroids = cluster_meta.get("centroids", [])
    if centroids:
        headers = [key.replace('_', ' ') for key in centroids[0].keys()]
        rows = [headers] + [[str(item[key]) for key in centroids[0].keys()] for item in centroids]
        table=Table(rows, repeatRows=1); table.setStyle(TableStyle([('BACKGROUND',(0,0),(-1,0),colors.HexColor('#d5f85c')),('GRID',(0,0),(-1,-1),.25,colors.grey),('FONTSIZE',(0,0),(-1,-1),6),('VALIGN',(0,0),(-1,-1),'TOP')]))
        story.extend([Paragraph('Feature-wise cluster comparison', styles['Heading2']), table, Spacer(1,10)])
    for item in cluster_meta.get('insights', []):
        section(f"Cluster {item['cluster']}: {item['urban_stress'].title()} urban stress", f"Stress index: {item['stress_index']}. Above average: {', '.join(item['above_average']) or 'none'}. Recommendations: {'; '.join(item['recommendations'])}.")
    scores = cluster_meta.get('elbow', [])
    if scores: section("Optimal cluster analysis", "Elbow and silhouette measurements were calculated from this dataset: " + "; ".join(f"k={item['k']} (inertia {item['inertia']}, silhouette {item['silhouette']})" for item in scores))
    section("Big Data pipeline status", "Pipeline commands are executed only on demand. This report does not claim a Sqoop, HDFS, or Hive transfer succeeded unless the dashboard command returned a zero exit status.")
    section("Conclusion", "Clusters describe observed operational patterns and should support, not replace, city-planning judgement.")
    doc.build(story)
