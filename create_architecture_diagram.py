"""
System Architecture Visualization
Creates a flowchart diagram of the dual-pipeline ML system
"""

import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch
import matplotlib.lines as mlines


def create_architecture_diagram():
    """Create and save system architecture diagram"""
    
    fig, ax = plt.subplots(1, 1, figsize=(14, 10))
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 10)
    ax.axis('off')
    
    # Title
    ax.text(5, 9.5, 'Smart Cable Health Monitor - Dual-Pipeline Architecture', 
            ha='center', va='top', fontsize=18, fontweight='bold')
    
    # Color scheme
    input_color = '#E3F2FD'      # Light blue
    model_color = '#FFF9C4'       # Light yellow
    fusion_color = '#C8E6C9'      # Light green
    output_color = '#FFCDD2'      # Light red
    edge_color = '#424242'        # Dark gray
    
    # ========================================================================
    # INPUTS LAYER
    # ========================================================================
    
    # Thermal Image Input
    box1 = FancyBboxPatch((0.5, 7.5), 1.8, 1, 
                          boxstyle="round,pad=0.1", 
                          edgecolor=edge_color, 
                          facecolor=input_color, 
                          linewidth=2)
    ax.add_patch(box1)
    ax.text(1.4, 8.3, 'Thermal Image', ha='center', va='center', fontsize=11, fontweight='bold')
    ax.text(1.4, 8.0, '(224×224 RGB)', ha='center', va='center', fontsize=9)
    ax.text(1.4, 7.75, 'Infrared Camera', ha='center', va='center', fontsize=8, style='italic')
    
    # Sensor Data Input
    box2 = FancyBboxPatch((7.7, 7.5), 1.8, 1,
                          boxstyle="round,pad=0.1",
                          edgecolor=edge_color,
                          facecolor=input_color,
                          linewidth=2)
    ax.add_patch(box2)
    ax.text(8.6, 8.3, 'Sensor Data', ha='center', va='center', fontsize=11, fontweight='bold')
    ax.text(8.6, 8.0, '(4 features)', ha='center', va='center', fontsize=9)
    ax.text(8.6, 7.75, 'ESP32 Sensors', ha='center', va='center', fontsize=8, style='italic')
    
    # ========================================================================
    # MODEL LAYER
    # ========================================================================
    
    # Image Model (CNN)
    box3 = FancyBboxPatch((0.3, 5.5), 2.2, 1.4,
                          boxstyle="round,pad=0.1",
                          edgecolor=edge_color,
                          facecolor=model_color,
                          linewidth=2)
    ax.add_patch(box3)
    ax.text(1.4, 6.5, 'Image Model', ha='center', va='center', fontsize=12, fontweight='bold')
    ax.text(1.4, 6.15, 'MobileNetV2 CNN', ha='center', va='center', fontsize=9)
    ax.text(1.4, 5.9, '14 layers', ha='center', va='center', fontsize=8)
    ax.text(1.4, 5.65, 'Transfer Learning', ha='center', va='center', fontsize=8, style='italic')
    
    # Sensor Model (RandomForest)
    box4 = FancyBboxPatch((7.5, 5.5), 2.2, 1.4,
                          boxstyle="round,pad=0.1",
                          edgecolor=edge_color,
                          facecolor=model_color,
                          linewidth=2)
    ax.add_patch(box4)
    ax.text(8.6, 6.5, 'Sensor Model', ha='center', va='center', fontsize=12, fontweight='bold')
    ax.text(8.6, 6.15, 'Random Forest', ha='center', va='center', fontsize=9)
    ax.text(8.6, 5.9, '100 estimators', ha='center', va='center', fontsize=8)
    ax.text(8.6, 5.65, 'StandardScaler', ha='center', va='center', fontsize=8, style='italic')
    
    # ========================================================================
    # PROBABILITY OUTPUTS
    # ========================================================================
    
    # Image probability
    box5 = FancyBboxPatch((0.5, 4.2), 1.8, 0.7,
                          boxstyle="round,pad=0.05",
                          edgecolor=edge_color,
                          facecolor='#BBDEFB',
                          linewidth=1.5)
    ax.add_patch(box5)
    ax.text(1.4, 4.7, 'image_prob', ha='center', va='center', fontsize=10, fontweight='bold')
    ax.text(1.4, 4.4, '(0.0 - 1.0)', ha='center', va='center', fontsize=8)
    
    # Sensor probability
    box6 = FancyBboxPatch((7.7, 4.2), 1.8, 0.7,
                          boxstyle="round,pad=0.05",
                          edgecolor=edge_color,
                          facecolor='#BBDEFB',
                          linewidth=1.5)
    ax.add_patch(box6)
    ax.text(8.6, 4.7, 'sensor_prob', ha='center', va='center', fontsize=10, fontweight='bold')
    ax.text(8.6, 4.4, '(0.0 - 1.0)', ha='center', va='center', fontsize=8)
    
    # ========================================================================
    # FUSION LAYER
    # ========================================================================
    
    box7 = FancyBboxPatch((3.5, 2.5), 3, 1.3,
                          boxstyle="round,pad=0.1",
                          edgecolor=edge_color,
                          facecolor=fusion_color,
                          linewidth=2.5)
    ax.add_patch(box7)
    ax.text(5, 3.5, 'Fusion Model', ha='center', va='center', fontsize=13, fontweight='bold')
    ax.text(5, 3.15, 'Logistic Regression / Weighted / GradientBoost', ha='center', va='center', fontsize=9)
    ax.text(5, 2.85, '+ Rule-Based Override Logic', ha='center', va='center', fontsize=8, style='italic')
    
    # ========================================================================
    # FINAL OUTPUT
    # ========================================================================
    
    box8 = FancyBboxPatch((3.5, 0.8), 3, 1.2,
                          boxstyle="round,pad=0.1",
                          edgecolor='#D32F2F',
                          facecolor=output_color,
                          linewidth=3)
    ax.add_patch(box8)
    ax.text(5, 1.7, 'FINAL OUTPUT', ha='center', va='center', fontsize=14, fontweight='bold')
    ax.text(5, 1.35, 'NORMAL (0) or FAULT (1)', ha='center', va='center', fontsize=11)
    ax.text(5, 1.05, '+ Confidence Score + Risk Level', ha='center', va='center', fontsize=9)
    
    # ========================================================================
    # ARROWS / CONNECTIONS
    # ========================================================================
    
    arrow_props = dict(arrowstyle='->', lw=2, color=edge_color)
    
    # Image input to model
    ax.annotate('', xy=(1.4, 6.9), xytext=(1.4, 8.5),
                arrowprops=arrow_props)
    
    # Sensor input to model
    ax.annotate('', xy=(8.6, 6.9), xytext=(8.6, 8.5),
                arrowprops=arrow_props)
    
    # Image model to prob
    ax.annotate('', xy=(1.4, 4.9), xytext=(1.4, 5.5),
                arrowprops=arrow_props)
    
    # Sensor model to prob
    ax.annotate('', xy=(8.6, 4.9), xytext=(8.6, 5.5),
                arrowprops=arrow_props)
    
    # Probs to fusion
    ax.annotate('', xy=(4.2, 3.2), xytext=(2.3, 4.5),
                arrowprops=dict(arrowstyle='->', lw=2, color=edge_color, 
                              connectionstyle="arc3,rad=.3"))
    
    ax.annotate('', xy=(5.8, 3.2), xytext=(7.7, 4.5),
                arrowprops=dict(arrowstyle='->', lw=2, color=edge_color,
                              connectionstyle="arc3,rad=-.3"))
    
    # Fusion to output
    ax.annotate('', xy=(5, 2.0), xytext=(5, 2.5),
                arrowprops=dict(arrowstyle='->', lw=3, color='#D32F2F'))
    
    # ========================================================================
    # ADDITIONAL ANNOTATIONS
    # ========================================================================
    
    # Data flow labels
    ax.text(1.4, 7.2, 'Preprocess\n& Resize', ha='center', va='center', 
            fontsize=7, bbox=dict(boxstyle='round', facecolor='white', alpha=0.8))
    
    ax.text(8.6, 7.2, 'Normalize\nStandardize', ha='center', va='center',
            fontsize=7, bbox=dict(boxstyle='round', facecolor='white', alpha=0.8))
    
    # Feature boxes on right
    feature_box = FancyBboxPatch((9.2, 6.5), 0.7, 1.2,
                                boxstyle="round,pad=0.05",
                                edgecolor='gray',
                                facecolor='white',
                                linewidth=1,
                                linestyle='--')
    ax.add_patch(feature_box)
    ax.text(9.55, 7.5, 'Features:', ha='center', fontsize=7, fontweight='bold')
    ax.text(9.55, 7.25, '• Temp', ha='center', fontsize=6)
    ax.text(9.55, 7.05, '• Humid', ha='center', fontsize=6)
    ax.text(9.55, 6.85, '• Current', ha='center', fontsize=6)
    ax.text(9.55, 6.65, '• Vibrate', ha='center', fontsize=6)
    
    # System info box
    info_text = (
        "System Performance:\n"
        "• Image Model: ~90% accuracy\n"
        "• Sensor Model: ~85% accuracy\n"
        "• Fusion Model: ~92% accuracy\n"
        "• Inference Time: <100ms\n"
        "• API Ready: FastAPI + Uvicorn"
    )
    ax.text(0.2, 3.5, info_text, ha='left', va='top', fontsize=7,
            bbox=dict(boxstyle='round', facecolor='#FFFDE7', alpha=0.9, 
                     edgecolor='gray', linewidth=1))
    
    # Legend
    legend_elements = [
        mpatches.Patch(facecolor=input_color, edgecolor=edge_color, label='Input Data'),
        mpatches.Patch(facecolor=model_color, edgecolor=edge_color, label='ML Models'),
        mpatches.Patch(facecolor=fusion_color, edgecolor=edge_color, label='Fusion Layer'),
        mpatches.Patch(facecolor=output_color, edgecolor='#D32F2F', label='Final Output')
    ]
    ax.legend(handles=legend_elements, loc='upper right', fontsize=8)
    
    # Footer
    ax.text(5, 0.2, 'Smart Cable Health Monitor - AI-Enabled IoT Fault Detection System',
            ha='center', va='center', fontsize=9, style='italic', color='gray')
    
    plt.tight_layout()
    
    # Save
    plt.savefig('data/system_architecture.png', dpi=300, bbox_inches='tight', facecolor='white')
    print("✓ System architecture diagram saved to: data/system_architecture.png")
    
    plt.show()


if __name__ == "__main__":
    print("\nGenerating System Architecture Diagram...")
    print("="*60)
    
    try:
        create_architecture_diagram()
        print("\n✓ Diagram generated successfully!")
        print("\nYou can use this diagram in:")
        print("  • Project presentations")
        print("  • IEEE paper")
        print("  • Project report")
        print("  • Viva demonstrations")
    except Exception as e:
        print(f"\n✗ Error generating diagram: {e}")
        import traceback
        traceback.print_exc()
