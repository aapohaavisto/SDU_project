import csv
from collections import defaultdict
import matplotlib.pyplot as plt
import numpy as np
import ast


#MODIFY THE WEIGHTS AND THE TRESHOLDS TO BE CONSIDERED CORRECT HERE!!!

dict_not_string = 0.7
partial_match_factor = 0.5
partial_position_factor = 0.2
position_tolerance = 0.1
length_tol=0.3
angle_tol=1.0
lattice_weights = {
    '1_param': 0.1,
    '2_params': 0.3,
    '3_params': 0.5,
    '4_params': 0.7,
    '5_params': 0.9
}
success_weight = 1
formula_weight = 1
space_group_weight = 1
position_weight = 1
lattice_param_weight = 1
# DO NOT MODIFY BELOW UNLESS YOU KNOW WHAT YOU ARE DOING!!!





def csv_to_dict_list(filename):
    """
    Convert CSV to list of dictionaries.
    Each row becomes a dict with column names as keys.
    """
    with open(filename, 'r') as file:
        reader = csv.DictReader(file)
        data = [row for row in reader]
    return data

def group_by_llm_model(csv_file):
    """Group CSV data by llm_model field."""
    
    # Read all data
    full = csv_to_dict_list(csv_file)
    
    # Group by llm_model
    by_models = defaultdict(list)
    
    for record in full:
        # Safely get llm_model
        model = record.get("llm_model", "unknown")
        
        # Handle empty values
        if not model or model.strip() == "":
            model = "unknown"
        
        by_models[model].append(record)
    
    return dict(by_models)

def get_success_percentages(by_models):
    results = {}
    for model, records in by_models.items():
        total = 0
        true_count = 0
        for record in records:
            total += 1
            # Handle both string and boolean values
            success = record.get("success", False)
            if isinstance(success, str):
                success = success.lower() == "true"
            if success:
                true_count += 1
        
        results[model] = {
            "success_percentage": (true_count / total) * 100 if total > 0 else 0,
            "success_count": true_count,
            "failure_count": total - true_count,
            "total": total
        }
    return results
        
            

def categorize_records(by_models):
    """
    Categorize records into three categories:
    1. Success: error_message is empty
    2. Dict format error: LLM returned chemical formula as dict instead of string
    3. Failed to identify: LLM failed to identify material
    """
    results = {}
    return_dict = {}
    for model, records in by_models.items():
        return_dict[model] = []
        success_count = 0
        dict_error_count = 0
        failed_count = 0

        
        for record in records:
            error_message = record.get("error_message", "")
            response = record.get("response", "")
            
            # Check if successful (error_message is empty)
            if not error_message or error_message.strip() == "":
                return_dict[model].append(record)
                success_count += 1
            
            # Check if LLM returned dict instead of string
            elif "dict" in error_message.lower() or "dictionary" in error_message.lower():
                return_dict[model].append(record)
                dict_error_count += 1
            
            # Check if LLM failed to identify material
            elif "failed to identify" in error_message.lower() or "could not identify" in error_message.lower():
                failed_count += 1
            
            # Catch any other errors (optional - put in failed category)
            else:
                failed_count += 1
        
        total = success_count + dict_error_count + failed_count
        results[model] = {
            "success": success_count,
            "dict_error": dict_error_count,
            "failed": failed_count,
            "total": total,
            "success_pct": (success_count / total) * 100 if total > 0 else 0,
            "dict_error_pct": (dict_error_count / total) * 100 if total > 0 else 0,
            "failed_pct": (failed_count / total) * 100 if total > 0 else 0
        }
    
    return results, return_dict

def plot_stacked_bar_chart(categorized_results):
    """
    Create a stacked bar chart showing the three categories for each model.
    """
    # Sort models alphabetically or by success rate
    models = list(categorized_results.keys())
    # Optional: sort by success rate descending
    models.sort(key=lambda x: categorized_results[x]["success_pct"], reverse=True)
    
    # Prepare data for plotting
    success_counts = [categorized_results[m]["success"] for m in models]
    dict_error_counts = [categorized_results[m]["dict_error"] for m in models]
    failed_counts = [categorized_results[m]["failed"] for m in models]
    
    # Set up the plot
    x = np.arange(len(models))
    width = 0.6  # Bar width
    
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 6))
    
    # Plot 1: Stacked bar chart (absolute counts)
    bars1 = ax1.bar(x, success_counts, width, label='Success (no error)', color='#2ecc71')
    bars2 = ax1.bar(x, dict_error_counts, width, bottom=success_counts, 
                    label='Dict format error', color='#e74c3c')
    bars3 = ax1.bar(x, failed_counts, width, 
                    bottom=[success_counts[i] + dict_error_counts[i] for i in range(len(models))],
                    label='Failed to identify', color='#95a5a6')
    
    ax1.set_xlabel('LLM Model', fontsize=12)
    ax1.set_ylabel('Number of Attempts', fontsize=12)
    ax1.set_title('LLM Performance on Crystal Benchmark', fontsize=14)
    ax1.set_xticks(x)
    ax1.set_xticklabels(models, rotation=45, ha='right', fontsize=10)
    ax1.legend(loc='upper right', fontsize=10)
    ax1.grid(axis='y', alpha=0.3)
    
    # Add value labels on bars
    for i, (s, d, f) in enumerate(zip(success_counts, dict_error_counts, failed_counts)):
        if s > 0:
            ax1.text(i, s/2, str(s), ha='center', va='center', fontsize=9, color='white', fontweight='bold')
        if d > 0:
            ax1.text(i, s + d/2, str(d), ha='center', va='center', fontsize=9, color='white', fontweight='bold')
        if f > 0:
            ax1.text(i, s + d + f/2, str(f), ha='center', va='center', fontsize=9, color='white', fontweight='bold')
    
    # Plot 2: 100% stacked bar chart (percentages)
    success_pcts = [categorized_results[m]["success_pct"] for m in models]
    dict_error_pcts = [categorized_results[m]["dict_error_pct"] for m in models]
    failed_pcts = [categorized_results[m]["failed_pct"] for m in models]
    
    bars1_pct = ax2.bar(x, success_pcts, width, label='Success', color='#2ecc71')
    bars2_pct = ax2.bar(x, dict_error_pcts, width, bottom=success_pcts, 
                        label='Dict format error', color='#e74c3c')
    bars3_pct = ax2.bar(x, failed_pcts, width, 
                        bottom=[success_pcts[i] + dict_error_pcts[i] for i in range(len(models))],
                        label='Failed to identify', color='#95a5a6')
    
    ax2.set_xlabel('LLM Model', fontsize=12)
    ax2.set_ylabel('Percentage (%)', fontsize=12)
    ax2.set_title('Relative Performance by Category', fontsize=14)
    ax2.set_xticks(x)
    ax2.set_xticklabels(models, rotation=45, ha='right', fontsize=10)
    ax2.legend(loc='upper right', fontsize=10)
    ax2.grid(axis='y', alpha=0.3)
    
    # Add percentage labels
    for i, (s, d, f) in enumerate(zip(success_pcts, dict_error_pcts, failed_pcts)):
        if s > 5:
            ax2.text(i, s/2, f'{s:.0f}%', ha='center', va='center', fontsize=8, color='white', fontweight='bold')
        if d > 5:
            ax2.text(i, s + d/2, f'{d:.0f}%', ha='center', va='center', fontsize=8, color='white', fontweight='bold')
        if f > 5:
            ax2.text(i, s + d + f/2, f'{f:.0f}%', ha='center', va='center', fontsize=8, color='white', fontweight='bold')
    
    plt.tight_layout()
    plt.savefig('llm_benchmark_results.png', dpi=300, bbox_inches='tight')
    plt.show()


def normalize_formula(formula):
    """
    Normalize chemical formula for comparison.
    Remove spaces, sort elements, etc.
    """
    if not formula or formula.strip() == "":
        return ""
    
    # Remove spaces
    formula = formula.replace(" ", "")
    
    # Optional: Sort elements for better comparison
    # This is a simple version - you might need more sophisticated normalization
    import re
    # Split into elements and numbers
    elements = re.findall('([A-Z][a-z]*)([0-9]*)', formula)
    # Sort by element name
    elements.sort(key=lambda x: x[0])
    # Rebuild formula
    normalized = "".join([f"{elem}{num}" if num else elem for elem, num in elements])
    
    return normalized

def categorize_by_formula_match(by_models):
    """
    Categorize records into three categories:
    1. Match: LLM formula == empirical formula
    2. Partial match: Similar but not exact (optional - you can adjust)
    3. No match: LLM formula != empirical formula
    4. Error: LLM failed to return a formula
    """
    results = {}
    return_dict = {}
    
    for model, records in by_models.items():
        return_dict[model] = []
        exact_match = 0
        partial_match = 0
        no_match = 0
        error_count = 0
        
        for record in records:
            llm_formula = record.get("llm_formula", "")
            emp_formula = record.get("mp_formula", "")
            error_message = record.get("error_message", "")
            
            # Check if there was an error
            if error_message and error_message.strip() != "" and error_message.strip() != "llm returned chemical formula as dict instead of string":
                error_count += 1
                continue
            
            # Normalize formulas for comparison
            llm_norm = normalize_formula(llm_formula)
            emp_norm = normalize_formula(emp_formula)
            
            # Check if empty
            if not llm_norm or not emp_norm:
                no_match += 1
            # Check for exact match
            elif llm_norm == emp_norm:
                exact_match += 1
                return_dict[model].append(record)
            # Check for partial match (e.g., same elements but different ratios)
            elif set(llm_norm) == set(emp_norm):  # Simple partial match
                partial_match += 1
            else:
                no_match += 1
        
        total = exact_match + partial_match + no_match + error_count
        results[model] = {
            "exact_match": exact_match,
            "partial_match": partial_match,
            "no_match": no_match,
            "error": error_count,
            "total": total,
            "exact_match_pct": (exact_match / total) * 100 if total > 0 else 0,
            "partial_match_pct": (partial_match / total) * 100 if total > 0 else 0,
            "no_match_pct": (no_match / total) * 100 if total > 0 else 0,
            "error_pct": (error_count / total) * 100 if total > 0 else 0
        }
    
    return results, return_dict

def plot_formula_matching_chart(categorized_results):
    """
    Create a stacked bar chart showing formula matching categories.
    """
    # Sort models by exact match percentage
    models = sorted(categorized_results.keys(), 
                   key=lambda x: categorized_results[x]["exact_match_pct"], 
                   reverse=True)
    
    # Prepare data
    exact_match = [categorized_results[m]["exact_match"] for m in models]
    partial_match = [categorized_results[m]["partial_match"] for m in models]
    no_match = [categorized_results[m]["no_match"] for m in models]
    errors = [categorized_results[m]["error"] for m in models]
    
    # Set up the plot
    x = np.arange(len(models))
    width = 0.7
    
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(15, 6))
    
    # Plot 1: Stacked bar chart (absolute counts)
    bars1 = ax1.bar(x, exact_match, width, label='Exact Match', color='#2ecc71')
    bars2 = ax1.bar(x, partial_match, width, bottom=exact_match, 
                    label='Partial Match', color='#f39c12')
    bars3 = ax1.bar(x, no_match, width, 
                    bottom=[exact_match[i] + partial_match[i] for i in range(len(models))],
                    label='No Match', color='#e74c3c')
    bars4 = ax1.bar(x, errors, width,
                    bottom=[exact_match[i] + partial_match[i] + no_match[i] for i in range(len(models))],
                    label='Error', color='#95a5a6')
    
    ax1.set_xlabel('LLM Model', fontsize=12)
    ax1.set_ylabel('Number of Attempts', fontsize=12)
    ax1.set_title('Formula Matching: LLM vs Empirical Formula', fontsize=14)
    ax1.set_xticks(x)
    ax1.set_xticklabels(models, rotation=45, ha='right', fontsize=10)
    ax1.legend(loc='upper right', fontsize=10)
    ax1.grid(axis='y', alpha=0.3)
    
    # Add value labels on bars
    for i, (ex, par, nom, err) in enumerate(zip(exact_match, partial_match, no_match, errors)):
        if ex > 0:
            ax1.text(i, ex/2, str(ex), ha='center', va='center', fontsize=8, color='white', fontweight='bold')
        if par > 0:
            ax1.text(i, ex + par/2, str(par), ha='center', va='center', fontsize=8, color='white', fontweight='bold')
        if nom > 0:
            ax1.text(i, ex + par + nom/2, str(nom), ha='center', va='center', fontsize=8, color='white', fontweight='bold')
        if err > 0:
            ax1.text(i, ex + par + nom + err/2, str(err), ha='center', va='center', fontsize=8, color='white', fontweight='bold')
    
    # Plot 2: 100% stacked bar chart (percentages)
    exact_pcts = [categorized_results[m]["exact_match_pct"] for m in models]
    partial_pcts = [categorized_results[m]["partial_match_pct"] for m in models]
    no_match_pcts = [categorized_results[m]["no_match_pct"] for m in models]
    error_pcts = [categorized_results[m]["error_pct"] for m in models]
    
    bars1_pct = ax2.bar(x, exact_pcts, width, label='Exact Match', color='#2ecc71')
    bars2_pct = ax2.bar(x, partial_pcts, width, bottom=exact_pcts, 
                        label='Partial Match', color='#f39c12')
    bars3_pct = ax2.bar(x, no_match_pcts, width, 
                        bottom=[exact_pcts[i] + partial_pcts[i] for i in range(len(models))],
                        label='No Match', color='#e74c3c')
    bars4_pct = ax2.bar(x, error_pcts, width,
                        bottom=[exact_pcts[i] + partial_pcts[i] + no_match_pcts[i] for i in range(len(models))],
                        label='Error', color='#95a5a6')
    
    ax2.set_xlabel('LLM Model', fontsize=12)
    ax2.set_ylabel('Percentage (%)', fontsize=12)
    ax2.set_title('Relative Performance by Category', fontsize=14)
    ax2.set_xticks(x)
    ax2.set_xticklabels(models, rotation=45, ha='right', fontsize=10)
    ax2.legend(loc='upper right', fontsize=10)
    ax2.set_ylim(0, 100)
    ax2.grid(axis='y', alpha=0.3)
    
    # Add percentage labels
    for i, (ex, par, nom, err) in enumerate(zip(exact_pcts, partial_pcts, no_match_pcts, error_pcts)):
        if ex > 5:
            ax2.text(i, ex/2, f'{ex:.0f}%', ha='center', va='center', fontsize=8, color='white', fontweight='bold')
        if par > 5:
            ax2.text(i, ex + par/2, f'{par:.0f}%', ha='center', va='center', fontsize=8, color='white', fontweight='bold')
        if nom > 5:
            ax2.text(i, ex + par + nom/2, f'{nom:.0f}%', ha='center', va='center', fontsize=8, color='white', fontweight='bold')
        if err > 5:
            ax2.text(i, ex + par + nom + err/2, f'{err:.0f}%', ha='center', va='center', fontsize=8, color='white', fontweight='bold')
    
    # Add total count on top of bars in percentage plot
    for i, model in enumerate(models):
        total = categorized_results[model]["total"]
        ax2.text(i, 102, f'n={total}', ha='center', va='bottom', fontsize=9, fontweight='bold')
    
    plt.tight_layout()
    plt.savefig('llm_formula_matching.png', dpi=300, bbox_inches='tight')
    plt.show()

def print_summary(categorized_results):
    """Print summary statistics."""
    print("\n" + "="*80)
    print("LLM FORMULA MATCHING RESULTS")
    print("="*80)
    
    # Calculate overall statistics
    total_exact = sum(stats["exact_match"] for stats in categorized_results.values())
    total_partial = sum(stats["partial_match"] for stats in categorized_results.values())
    total_no_match = sum(stats["no_match"] for stats in categorized_results.values())
    total_errors = sum(stats["error"] for stats in categorized_results.values())
    total_overall = total_exact + total_partial + total_no_match + total_errors
    
    print(f"\nOVERALL (all models combined):")
    print(f"  Total attempts: {total_overall}")
    print(f"  ✅ Exact match: {total_exact} ({total_exact/total_overall*100:.1f}%)")
    print(f"  ⚠️  Partial match: {total_partial} ({total_partial/total_overall*100:.1f}%)")
    print(f"  ❌ No match: {total_no_match} ({total_no_match/total_overall*100:.1f}%)")
    print(f"  💥 Error: {total_errors} ({total_errors/total_overall*100:.1f}%)")
    
    print("\n" + "-"*80)
    
    for model, stats in categorized_results.items():
        print(f"\n{model}:")
        print(f"  Total: {stats['total']}")
        print(f"  ✅ Exact match: {stats['exact_match']} ({stats['exact_match_pct']:.1f}%)")
        print(f"  ⚠️  Partial match: {stats['partial_match']} ({stats['partial_match_pct']:.1f}%)")
        print(f"  ❌ No match: {stats['no_match']} ({stats['no_match_pct']:.1f}%)")
        print(f"  💥 Error: {stats['error']} ({stats['error_pct']:.1f}%)")


def sanitize_space_group(sg_string):
    """
    Sanitize space group string by taking only the part before the first space.
    Also removes any extra whitespace and converts to lowercase for comparison.
    """
    if not sg_string or sg_string.strip() == "":
        return ""
    
    # Strip whitespace
    sg_string = sg_string.strip()
    
    # Take everything before the first space
    if ' ' in sg_string:
        sg_string = sg_string.split(' ')[0]
    
    # Remove any remaining special characters or standardize
    sg_string = sg_string.strip().lower()
    
    return sg_string

def categorize_by_space_group_match(by_models):
    """
    Categorize records into three categories:
    1. Match: LLM space group == MP space group (after sanitization)
    2. No match: LLM space group != MP space group
    3. Error: LLM failed to return a space group (error_message not empty)
    """
    results = {}
    return_dict = {}
    
    for model, records in by_models.items():
        return_dict[model] = []
        exact_match = 0
        no_match = 0
        error_count = 0
        
        for record in records:
            llm_sg = record.get("llm_space_group", "")
            mp_sg = record.get("mp_space_group", "")
            error_message = record.get("error_message", "")
            
            # Check if there was an error
            if error_message and error_message.strip() != "" and error_message.strip() != "llm returned chemical formula as dict instead of string":
                error_count += 1
                continue
            
            # Sanitize space groups
            llm_sanitized = sanitize_space_group(llm_sg)
            mp_sanitized = sanitize_space_group(mp_sg)
            
            # Check if either is empty
            if not llm_sanitized or not mp_sanitized:
                no_match += 1
            # Check for exact match
            elif llm_sanitized == mp_sanitized:
                return_dict[model].append(record)
                exact_match += 1
            else:
                no_match += 1
        
        total = exact_match + no_match + error_count
        results[model] = {
            "exact_match": exact_match,
            "no_match": no_match,
            "error": error_count,
            "total": total,
            "exact_match_pct": (exact_match / total) * 100 if total > 0 else 0,
            "no_match_pct": (no_match / total) * 100 if total > 0 else 0,
            "error_pct": (error_count / total) * 100 if total > 0 else 0
        }
    
    return results, return_dict

def plot_space_group_matching_chart(categorized_results):
    """
    Create a stacked bar chart showing space group matching categories.
    """
    # Sort models by exact match percentage
    models = sorted(categorized_results.keys(), 
                   key=lambda x: categorized_results[x]["exact_match_pct"], 
                   reverse=True)
    
    # Prepare data
    exact_match = [categorized_results[m]["exact_match"] for m in models]
    no_match = [categorized_results[m]["no_match"] for m in models]
    errors = [categorized_results[m]["error"] for m in models]
    
    # Set up the plot
    x = np.arange(len(models))
    width = 0.7
    
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(15, 6))
    
    # Plot 1: Stacked bar chart (absolute counts)
    bars1 = ax1.bar(x, exact_match, width, label='Exact Match', color='#2ecc71')
    bars2 = ax1.bar(x, no_match, width, bottom=exact_match, 
                    label='No Match', color='#e74c3c')
    bars3 = ax1.bar(x, errors, width,
                    bottom=[exact_match[i] + no_match[i] for i in range(len(models))],
                    label='Error', color='#95a5a6')
    
    ax1.set_xlabel('LLM Model', fontsize=12)
    ax1.set_ylabel('Number of Attempts', fontsize=12)
    ax1.set_title('Space Group Matching: LLM vs MP (Materials Project)', fontsize=14)
    ax1.set_xticks(x)
    ax1.set_xticklabels(models, rotation=45, ha='right', fontsize=10)
    ax1.legend(loc='upper right', fontsize=10)
    ax1.grid(axis='y', alpha=0.3)
    
    # Add value labels on bars
    for i, (ex, nom, err) in enumerate(zip(exact_match, no_match, errors)):
        if ex > 0:
            ax1.text(i, ex/2, str(ex), ha='center', va='center', fontsize=8, color='white', fontweight='bold')
        if nom > 0:
            ax1.text(i, ex + nom/2, str(nom), ha='center', va='center', fontsize=8, color='white', fontweight='bold')
        if err > 0:
            ax1.text(i, ex + nom + err/2, str(err), ha='center', va='center', fontsize=8, color='white', fontweight='bold')
    
    # Plot 2: 100% stacked bar chart (percentages)
    exact_pcts = [categorized_results[m]["exact_match_pct"] for m in models]
    no_match_pcts = [categorized_results[m]["no_match_pct"] for m in models]
    error_pcts = [categorized_results[m]["error_pct"] for m in models]
    
    bars1_pct = ax2.bar(x, exact_pcts, width, label='Exact Match', color='#2ecc71')
    bars2_pct = ax2.bar(x, no_match_pcts, width, bottom=exact_pcts, 
                        label='No Match', color='#e74c3c')
    bars3_pct = ax2.bar(x, error_pcts, width,
                        bottom=[exact_pcts[i] + no_match_pcts[i] for i in range(len(models))],
                        label='Error', color='#95a5a6')
    
    ax2.set_xlabel('LLM Model', fontsize=12)
    ax2.set_ylabel('Percentage (%)', fontsize=12)
    ax2.set_title('Relative Performance by Category', fontsize=14)
    ax2.set_xticks(x)
    ax2.set_xticklabels(models, rotation=45, ha='right', fontsize=10)
    ax2.legend(loc='upper right', fontsize=10)
    ax2.set_ylim(0, 100)
    ax2.grid(axis='y', alpha=0.3)
    
    # Add percentage labels
    for i, (ex, nom, err) in enumerate(zip(exact_pcts, no_match_pcts, error_pcts)):
        if ex > 5:
            ax2.text(i, ex/2, f'{ex:.0f}%', ha='center', va='center', fontsize=8, color='white', fontweight='bold')
        if nom > 5:
            ax2.text(i, ex + nom/2, f'{nom:.0f}%', ha='center', va='center', fontsize=8, color='white', fontweight='bold')
        if err > 5:
            ax2.text(i, ex + nom + err/2, f'{err:.0f}%', ha='center', va='center', fontsize=8, color='white', fontweight='bold')
    
    # Add total count on top of bars in percentage plot
    for i, model in enumerate(models):
        total = categorized_results[model]["total"]
        ax2.text(i, 102, f'n={total}', ha='center', va='bottom', fontsize=9, fontweight='bold')
    
    plt.tight_layout()
    plt.savefig('llm_space_group_matching.png', dpi=300, bbox_inches='tight')
    plt.show()

def print_summary(categorized_results):
    """Print summary statistics."""
    print("\n" + "="*80)
    print("LLM SPACE GROUP MATCHING RESULTS (vs Materials Project)")
    print("="*80)
    
    # Calculate overall statistics
    total_exact = sum(stats["exact_match"] for stats in categorized_results.values())
    total_no_match = sum(stats["no_match"] for stats in categorized_results.values())
    total_errors = sum(stats["error"] for stats in categorized_results.values())
    total_overall = total_exact + total_no_match + total_errors
    
    print(f"\nOVERALL (all models combined):")
    print(f"  Total attempts: {total_overall}")
    print(f"  ✅ Exact match: {total_exact} ({total_exact/total_overall*100:.1f}%)")
    print(f"  ❌ No match: {total_no_match} ({total_no_match/total_overall*100:.1f}%)")
    print(f"  💥 Error: {total_errors} ({total_errors/total_overall*100:.1f}%)")
    
    print("\n" + "-"*80)
    print("\nSpace group sanitization examples:")
    print("  'P 1 21/c 1' -> 'p'")
    print("  'C 1 2/c 1' -> 'c'")
    print("  'P 1 21/n 1' -> 'p'")
    print("  'F m -3 m' -> 'f'")
    
    print("\n" + "-"*80)
    
    for model, stats in categorized_results.items():
        print(f"\n{model}:")
        print(f"  Total: {stats['total']}")
        print(f"  ✅ Exact match: {stats['exact_match']} ({stats['exact_match_pct']:.1f}%)")
        print(f"  ❌ No match: {stats['no_match']} ({stats['no_match_pct']:.1f}%)")
        print(f"  💥 Error: {stats['error']} ({stats['error_pct']:.1f}%)")

def debug_space_group_comparison(categorized_results, by_models):
    """Debug function to see actual comparisons."""
    print("\n" + "="*80)
    print("DEBUG: Sample Space Group Comparisons")
    print("="*80)
    
    for model, records in by_models.items():
        print(f"\n{model} examples:")
        count = 0
        for record in records[:5]:  # Show first 5 examples
            llm_sg = record.get("llm_space_group", "")
            mp_sg = record.get("mp_space_group", "")
            error = record.get("error_message", "")
            
            llm_sanitized = sanitize_space_group(llm_sg)
            mp_sanitized = sanitize_space_group(mp_sg)
            
            match_status = "✅ MATCH" if llm_sanitized == mp_sanitized and llm_sanitized else "❌ NO MATCH"
            if error:
                match_status = "💥 ERROR"
            
            print(f"  {match_status}")
            print(f"    Original LLM: '{llm_sg}' -> sanitized: '{llm_sanitized}'")
            print(f"    Original MP:  '{mp_sg}' -> sanitized: '{mp_sanitized}'")
            count += 1
            if count >= 3:
                break



def parse_lattice_dict(lattice_string):
    """
    Parse lattice parameter string into a dictionary.
    Handles both string representations and actual dicts.
    """
    if not lattice_string or lattice_string.strip() == "":
        #print("string empty")
        return None
    
    try:
        # If it's already a dict
        if isinstance(lattice_string, dict):
            return lattice_string
        
        # If it's a string, try to evaluate it
        if isinstance(lattice_string, str):
            #print("is string!!")
            # Handle possible single quotes vs double quotes
            lattice_string = lattice_string.replace("'", '"')
            #print("handled single quotes!")
            lattice_dict = ast.literal_eval(lattice_string)
            return lattice_dict
    except:
        #print("exception")
        return None
    
    #print("default none")
    return None

def compare_lattice_parameters(llm_lattice, mp_lattice, length_tol=0.3, angle_tol=1.0):
    """
    Compare LLM lattice parameters with MP lattice parameters.
    
    Returns:
        dict with keys:
        - 'exact_match': All parameters within tolerance
        - 'partial_match': Some parameters match
        - 'no_match': No parameters match or invalid data
        - 'details': Dictionary with individual parameter matching
    """
    if not llm_lattice or not mp_lattice:
        return {'match_type': 'no_match', 'details': None}
    
    # Extract parameters with defaults if missing
    llm_a = llm_lattice.get('a', None)
    llm_b = llm_lattice.get('b', None)
    llm_c = llm_lattice.get('c', None)
    llm_alpha = llm_lattice.get('alpha', None)
    llm_beta = llm_lattice.get('beta', None)
    llm_gamma = llm_lattice.get('gamma', None)
    
    mp_a = mp_lattice.get('a', None)
    mp_b = mp_lattice.get('b', None)
    mp_c = mp_lattice.get('c', None)
    mp_alpha = mp_lattice.get('alpha', None)
    mp_beta = mp_lattice.get('beta', None)
    mp_gamma = mp_lattice.get('gamma', None)
    
    # Compare each parameter
    comparisons = {
        'a': (llm_a is not None and mp_a is not None and abs(llm_a - mp_a) <= length_tol),
        'b': (llm_b is not None and mp_b is not None and abs(llm_b - mp_b) <= length_tol),
        'c': (llm_c is not None and mp_c is not None and abs(llm_c - mp_c) <= length_tol),
        'alpha': (llm_alpha is not None and mp_alpha is not None and abs(llm_alpha - mp_alpha) <= angle_tol),
        'beta': (llm_beta is not None and mp_beta is not None and abs(llm_beta - mp_beta) <= angle_tol),
        'gamma': (llm_gamma is not None and mp_gamma is not None and abs(llm_gamma - mp_gamma) <= angle_tol)
    }
    
    # Count matches
    matches = sum(comparisons.values())
    total_params = len([p for p in comparisons.values() if p is not False])  # Count only compared params
    
    if matches == 6:
        match_type = 'exact_match'
    elif matches > 0:
        match_type = 'partial_match'
    else:
        match_type = 'no_match'
    
    return {
        'match_type': match_type,
        'matches': matches,
        'total': 6,
        'details': comparisons
    }

def categorize_by_lattice_match(by_models, length_tol=0.3, angle_tol=1.0):
    """
    Categorize records based on lattice parameter matching.
    Categories:
    1. exact_match: All 6 parameters match within tolerance
    2. partial_match: Some parameters match (1-5)
    3. no_match: No parameters match
    4. error: LLM failed to return lattice parameters
    """
    results = {}
    return_dict = {}
    
    for model, records in by_models.items():
        return_dict[model] = []
        exact_match = 0
        partial_match = 0
        no_match = 0
        error_count = 0
        
        # Store detailed statistics for partial matches
        partial_details = {
            '1_param': 0,
            '2_params': 0,
            '3_params': 0,
            '4_params': 0,
            '5_params': 0
        }
        
        # Track which parameters are most commonly correct
        param_correct_counts = defaultdict(int)
        total_valid = 0
        
        for record in records:
            llm_lattice_str = record.get("llm_lattice_params", "")
            mp_lattice_str = record.get("mp_lattice_params", "")
            error_message = record.get("error_message", "")
            
            # Check if there was an error
            if error_message and error_message.strip() != "" and error_message.strip() != "llm returned chemical formula as dict instead of string":
                error_count += 1
                continue
            
            # Parse lattice parameters
            llm_lattice = parse_lattice_dict(llm_lattice_str)
            mp_lattice = parse_lattice_dict(mp_lattice_str)
            
            # Compare
            comparison = compare_lattice_parameters(llm_lattice, mp_lattice, length_tol, angle_tol)
            
            if comparison['match_type'] == 'exact_match':
                exact_match += 1
                return_dict[model].append(record)
                # Track which parameters were correct
                for param, correct in comparison['details'].items():
                    if correct:
                        param_correct_counts[param] += 1
                total_valid += 1
                
            elif comparison['match_type'] == 'partial_match':
                partial_match += 1
                # Track how many parameters matched
                match_count = comparison['matches']
                if match_count == 1:
                    partial_details['1_param'] += 1
                elif match_count == 2:
                    partial_details['2_params'] += 1
                elif match_count == 3:
                    partial_details['3_params'] += 1
                elif match_count == 4:
                    partial_details['4_params'] += 1
                elif match_count == 5:
                    partial_details['5_params'] += 1
                
                # Track which parameters were correct
                for param, correct in comparison['details'].items():
                    if correct:
                        param_correct_counts[param] += 1
                total_valid += 1
                
            elif comparison['match_type'] == 'no_match':
                no_match += 1
                total_valid += 1
        
        total = exact_match + partial_match + no_match + error_count
        results[model] = {
            "exact_match": exact_match,
            "partial_match": partial_match,
            "no_match": no_match,
            "error": error_count,
            "total": total,
            "exact_match_pct": (exact_match / total) * 100 if total > 0 else 0,
            "partial_match_pct": (partial_match / total) * 100 if total > 0 else 0,
            "no_match_pct": (no_match / total) * 100 if total > 0 else 0,
            "error_pct": (error_count / total) * 100 if total > 0 else 0,
            "partial_details": partial_details,
            "param_correct_counts": dict(param_correct_counts),
            "total_valid": total_valid
        }
    
    return results, return_dict

def plot_lattice_matching_chart(categorized_results):
    """
    Create a stacked bar chart showing lattice parameter matching categories.
    """
    # Sort models by exact match percentage
    models = sorted(categorized_results.keys(), 
                   key=lambda x: categorized_results[x]["exact_match_pct"], 
                   reverse=True)
    
    # Prepare data
    #print(categorized_results)
    exact_match = [categorized_results[m]["exact_match"] for m in models]
    partial_match = [categorized_results[m]["partial_match"] for m in models]
    no_match = [categorized_results[m]["no_match"] for m in models]
    errors = [categorized_results[m]["error"] for m in models]
    
    # Set up the plot
    x = np.arange(len(models))
    width = 0.7
    
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(16, 7))
    
    # Plot 1: Stacked bar chart (absolute counts)
    bars1 = ax1.bar(x, exact_match, width, label='Exact Match (6/6)', color='#2ecc71')
    bars2 = ax1.bar(x, partial_match, width, bottom=exact_match, 
                    label='Partial Match (1-5/6)', color='#f39c12')
    bars3 = ax1.bar(x, no_match, width, 
                    bottom=[exact_match[i] + partial_match[i] for i in range(len(models))],
                    label='No Match (0/6)', color='#e74c3c')
    bars4 = ax1.bar(x, errors, width,
                    bottom=[exact_match[i] + partial_match[i] + no_match[i] for i in range(len(models))],
                    label='Error', color='#95a5a6')
    
    ax1.set_xlabel('LLM Model', fontsize=12)
    ax1.set_ylabel('Number of Attempts', fontsize=12)
    ax1.set_title('Lattice Parameter Matching: LLM vs MP\n(Tolerance: ±0.3 Å, ±1.0°)', fontsize=14)
    ax1.set_xticks(x)
    ax1.set_xticklabels(models, rotation=45, ha='right', fontsize=10)
    ax1.legend(loc='upper right', fontsize=10)
    ax1.grid(axis='y', alpha=0.3)
    
    # Add value labels on bars
    for i, (ex, par, nom, err) in enumerate(zip(exact_match, partial_match, no_match, errors)):
        if ex > 0:
            ax1.text(i, ex/2, str(ex), ha='center', va='center', fontsize=8, color='white', fontweight='bold')
        if par > 0:
            ax1.text(i, ex + par/2, str(par), ha='center', va='center', fontsize=8, color='white', fontweight='bold')
        if nom > 0:
            ax1.text(i, ex + par + nom/2, str(nom), ha='center', va='center', fontsize=8, color='white', fontweight='bold')
        if err > 0:
            ax1.text(i, ex + par + nom + err/2, str(err), ha='center', va='center', fontsize=8, color='white', fontweight='bold')
    
    # Plot 2: 100% stacked bar chart (percentages)
    exact_pcts = [categorized_results[m]["exact_match_pct"] for m in models]
    partial_pcts = [categorized_results[m]["partial_match_pct"] for m in models]
    no_match_pcts = [categorized_results[m]["no_match_pct"] for m in models]
    error_pcts = [categorized_results[m]["error_pct"] for m in models]
    
    bars1_pct = ax2.bar(x, exact_pcts, width, label='Exact Match', color='#2ecc71')
    bars2_pct = ax2.bar(x, partial_pcts, width, bottom=exact_pcts, 
                        label='Partial Match', color='#f39c12')
    bars3_pct = ax2.bar(x, no_match_pcts, width, 
                        bottom=[exact_pcts[i] + partial_pcts[i] for i in range(len(models))],
                        label='No Match', color='#e74c3c')
    bars4_pct = ax2.bar(x, error_pcts, width,
                        bottom=[exact_pcts[i] + partial_pcts[i] + no_match_pcts[i] for i in range(len(models))],
                        label='Error', color='#95a5a6')
    
    ax2.set_xlabel('LLM Model', fontsize=12)
    ax2.set_ylabel('Percentage (%)', fontsize=12)
    ax2.set_title('Relative Performance by Category', fontsize=14)
    ax2.set_xticks(x)
    ax2.set_xticklabels(models, rotation=45, ha='right', fontsize=10)
    ax2.legend(loc='upper right', fontsize=10)
    ax2.set_ylim(0, 100)
    ax2.grid(axis='y', alpha=0.3)
    
    # Add percentage labels
    for i, (ex, par, nom, err) in enumerate(zip(exact_pcts, partial_pcts, no_match_pcts, error_pcts)):
        if ex > 5:
            ax2.text(i, ex/2, f'{ex:.0f}%', ha='center', va='center', fontsize=8, color='white', fontweight='bold')
        if par > 5:
            ax2.text(i, ex + par/2, f'{par:.0f}%', ha='center', va='center', fontsize=8, color='white', fontweight='bold')
        if nom > 5:
            ax2.text(i, ex + par + nom/2, f'{nom:.0f}%', ha='center', va='center', fontsize=8, color='white', fontweight='bold')
        if err > 5:
            ax2.text(i, ex + par + nom + err/2, f'{err:.0f}%', ha='center', va='center', fontsize=8, color='white', fontweight='bold')
    
    # Add total count on top of bars
    for i, model in enumerate(models):
        total = categorized_results[model]["total"]
        ax2.text(i, 102, f'n={total}', ha='center', va='bottom', fontsize=9, fontweight='bold')
    
    plt.tight_layout()
    plt.savefig('llm_lattice_parameters_matching.png', dpi=300, bbox_inches='tight')
    plt.show()

def plot_partial_match_breakdown(categorized_results):
    """
    Create a secondary plot showing the breakdown of partial matches.
    """
    models = list(categorized_results.keys())
    
    # Prepare data for partial match breakdown
    param_counts = {
        '1 param': [categorized_results[m]["partial_details"]['1_param'] for m in models],
        '2 params': [categorized_results[m]["partial_details"]['2_params'] for m in models],
        '3 params': [categorized_results[m]["partial_details"]['3_params'] for m in models],
        '4 params': [categorized_results[m]["partial_details"]['4_params'] for m in models],
        '5 params': [categorized_results[m]["partial_details"]['5_params'] for m in models]
    }
    
    fig, ax = plt.subplots(figsize=(12, 6))
    x = np.arange(len(models))
    width = 0.15
    colors = ['#ffcccc', '#ff9999', '#ff6666', '#ff3333', '#cc0000']
    
    bottom = np.zeros(len(models))
    for i, (label, counts) in enumerate(param_counts.items()):
        ax.bar(x, counts, width, label=label, color=colors[i], alpha=0.8)
    
    ax.set_xlabel('LLM Model', fontsize=12)
    ax.set_ylabel('Number of Partial Matches', fontsize=12)
    ax.set_title('Breakdown of Partial Matches by Number of Correct Parameters', fontsize=14)
    ax.set_xticks(x)
    ax.set_xticklabels(models, rotation=45, ha='right', fontsize=10)
    ax.legend(loc='upper right', fontsize=10)
    ax.grid(axis='y', alpha=0.3)
    
    plt.tight_layout()
    plt.savefig('llm_lattice_partial_breakdown.png', dpi=300, bbox_inches='tight')
    plt.show()

def plot_parameter_accuracy(categorized_results):
    """
    Plot which lattice parameters are most commonly predicted correctly.
    """
    # Collect parameter accuracy across all models
    all_params = ['a', 'b', 'c', 'alpha', 'beta', 'gamma']
    param_labels = ['a (Å)', 'b (Å)', 'c (Å)', 'α (°)', 'β (°)', 'γ (°)']
    
    fig, ax = plt.subplots(figsize=(12, 6))
    
    models = list(categorized_results.keys())
    x = np.arange(len(all_params))
    width = 0.8 / len(models)
    
    for idx, model in enumerate(models):
        if categorized_results[model]["total_valid"] > 0:
            accuracy = []
            for param in all_params:
                correct = categorized_results[model]["param_correct_counts"].get(param, 0)
                total = categorized_results[model]["total_valid"]
                accuracy.append((correct / total) * 100 if total > 0 else 0)
            
            offset = (idx - len(models)/2) * width + width/2
            ax.bar(x + offset, accuracy, width, label=model, alpha=0.7)
    
    ax.set_xlabel('Lattice Parameter', fontsize=12)
    ax.set_ylabel('Accuracy (%)', fontsize=12)
    ax.set_title('Parameter-Specific Accuracy Across Models', fontsize=14)
    ax.set_xticks(x)
    ax.set_xticklabels(param_labels, fontsize=11)
    ax.legend(loc='upper right', fontsize=10)
    ax.set_ylim(0, 100)
    ax.grid(axis='y', alpha=0.3)
    
    plt.tight_layout()
    plt.savefig('llm_lattice_parameter_accuracy.png', dpi=300, bbox_inches='tight')
    plt.show()

def print_summary(categorized_results):
    """Print summary statistics."""
    print("\n" + "="*80)
    print("LLM LATTICE PARAMETER MATCHING RESULTS (vs Materials Project)")
    print(f"Tolerances: ±0.3 Å for lengths, ±1.0° for angles")
    print("="*80)
    
    # Calculate overall statistics
    total_exact = sum(stats["exact_match"] for stats in categorized_results.values())
    total_partial = sum(stats["partial_match"] for stats in categorized_results.values())
    total_no_match = sum(stats["no_match"] for stats in categorized_results.values())
    total_errors = sum(stats["error"] for stats in categorized_results.values())
    total_overall = total_exact + total_partial + total_no_match + total_errors
    
    print(f"\nOVERALL (all models combined):")
    print(f"  Total attempts: {total_overall}")
    print(f"  ✅ Exact match (6/6): {total_exact} ({total_exact/total_overall*100:.1f}%)")
    print(f"  ⚠️  Partial match (1-5/6): {total_partial} ({total_partial/total_overall*100:.1f}%)")
    print(f"  ❌ No match (0/6): {total_no_match} ({total_no_match/total_overall*100:.1f}%)")
    print(f"  💥 Error: {total_errors} ({total_errors/total_overall*100:.1f}%)")
    
    print("\n" + "-"*80)
    
    for model, stats in categorized_results.items():
        print(f"\n{model}:")
        print(f"  Total: {stats['total']}")
        print(f"  ✅ Exact match: {stats['exact_match']} ({stats['exact_match_pct']:.1f}%)")
        print(f"  ⚠️  Partial match: {stats['partial_match']} ({stats['partial_match_pct']:.1f}%)")
        if stats['partial_match'] > 0:
            print(f"     Breakdown of partial matches:")
            for k, v in stats['partial_details'].items():
                if v > 0:
                    print(f"       - {k}: {v}")
        print(f"  ❌ No match: {stats['no_match']} ({stats['no_match_pct']:.1f}%)")
        print(f"  💥 Error: {stats['error']} ({stats['error_pct']:.1f}%)")

def debug_lattice_comparison(by_models, length_tol=0.3, angle_tol=1.0):
    """Debug function to see actual comparisons."""
    print("\n" + "="*80)
    print("DEBUG: Sample Lattice Parameter Comparisons")
    print("="*80)
    
    for model, records in by_models.items():
        print(f"\n{model} examples:")
        count = 0
        for record in records[:5]:
            llm_lattice_str = record.get("llm_lattice_params", "")
            mp_lattice_str = record.get("mp_lattice_params", "")
            error = record.get("error_message", "")
            
            if error and error.strip():
                print(f"  💥 ERROR: {error[:100]}")
                continue
            
            llm_lattice = parse_lattice_dict(llm_lattice_str)
            mp_lattice = parse_lattice_dict(mp_lattice_str)
            #print(mp_lattice_str)
            #sprint(mp_lattice)
            if llm_lattice and mp_lattice:
                comparison = compare_lattice_parameters(llm_lattice, mp_lattice, length_tol, angle_tol)
                
                print(f"  {comparison['match_type'].upper()}: {comparison['matches']}/{comparison['total']} parameters match")
                print(f"    LLM: a={llm_lattice.get('a'):.3f}, b={llm_lattice.get('b'):.3f}, c={llm_lattice.get('c'):.3f}, α={llm_lattice.get('alpha'):.1f}, β={llm_lattice.get('beta'):.1f}, γ={llm_lattice.get('gamma'):.1f}")
                print(f"    MP:  a={mp_lattice.get('a'):.3f}, b={mp_lattice.get('b'):.3f}, c={mp_lattice.get('c'):.3f}, α={mp_lattice.get('alpha'):.1f}, β={mp_lattice.get('beta'):.1f}, γ={mp_lattice.get('gamma'):.1f}")
                print(f"    Matches: {[p for p, c in comparison['details'].items() if c]}")
            else:
                print(f"  ❌ Failed to parse: LLM={llm_lattice}, MP={mp_lattice}")
            
            count += 1
            if count >= 3:
                break


def count_correct_positions_by_model(by_model, tolerance=0.1):
    """
    Count correct atomic positions for each model in the by_model dictionary.
    
    Args:
        by_model: Dictionary with model names as keys and list of records as values
        tolerance: Maximum allowed distance in Ångströms
    
    Returns:
        Dictionary with model names and their correct position counts
    """
    results = {}
    
    for model_name, records in by_model.items():
        total_correct = 0
        total_positions = 0
        
        for record in records:
            # Skip if there's an error
            if record.get('error_message') and record.get('error_message').strip():
                continue
            
            llm_positions = record.get('llm_atomic_positions', [])
            mp_positions = record.get('mp_atomic_positions', [])
            
            # Parse if they're strings
            if isinstance(llm_positions, str):
                try:
                    import ast
                    llm_positions = ast.literal_eval(llm_positions)
                except:
                    llm_positions = []
            
            if isinstance(mp_positions, str):
                try:
                    import ast
                    mp_positions = ast.literal_eval(mp_positions)
                except:
                    mp_positions = []
            
            if not llm_positions or not mp_positions:
                continue
            
            # Count correct positions for this record
            correct = 0
            for llm_atom in llm_positions:
                llm_pos = np.array(llm_atom.get('position', [0, 0, 0]))
                llm_element = llm_atom.get('element')
                
                for mp_atom in mp_positions:
                    if mp_atom.get('element') != llm_element:
                        continue
                    
                    mp_pos = np.array(mp_atom.get('position', [0, 0, 0]))
                    distance = np.linalg.norm(llm_pos - mp_pos)
                    
                    if distance <= tolerance:
                        correct += 1
                        break
            
            total_correct += correct
            total_positions += len(llm_positions)
        
        results[model_name] = {
            'correct_positions': total_correct,
            'total_positions': total_positions,
            'percentage': (total_correct / total_positions * 100) if total_positions > 0 else 0
        }
    
    return results


# Even simpler - just return the count per model
def get_correct_position_counts(by_model, tolerance=0.1):
    """
    Returns a dictionary with model names and their total correct position counts.
    """
    results = {}
    
    for model_name, records in by_model.items():
        correct_count = 0
        
        for record in records:
            # Skip errors
            if record.get('error_message') and record.get('error_message').strip():
                continue
            
            llm_positions = record.get('llm_atomic_positions', [])
            mp_positions = record.get('mp_atomic_positions', [])
            
            # Parse if needed
            if isinstance(llm_positions, str):
                try:
                    import ast
                    llm_positions = ast.literal_eval(llm_positions)
                except:
                    llm_positions = []
            
            if isinstance(mp_positions, str):
                try:
                    import ast
                    mp_positions = ast.literal_eval(mp_positions)
                except:
                    mp_positions = []
            
            # Count matches
            for llm_atom in llm_positions:
                llm_pos = np.array(llm_atom.get('position', [0, 0, 0]))
                llm_element = llm_atom.get('element')
                
                for mp_atom in mp_positions:
                    if mp_atom.get('element') == llm_element:
                        mp_pos = np.array(mp_atom.get('position', [0, 0, 0]))
                        if np.linalg.norm(llm_pos - mp_pos) <= tolerance:
                            correct_count += 1
                            break
        
        results[model_name] = correct_count
    
    return results
def plot_positions_matching_chart(categorized_results):
    """
    Create a stacked bar chart for atomic positions matching.
    """
    # Filter models with data
    models = [m for m in categorized_results.keys() if categorized_results[m]["total"] > 0]
    
    if not models:
        print("No data to plot!")
        return
    
    # Sort by exact match percentage
    models.sort(key=lambda x: categorized_results[x]["exact_match_pct"], reverse=True)
    
    # Prepare data
    exact_match = [categorized_results[m]["exact_match"] for m in models]
    partial_match = [categorized_results[m]["partial_match"] for m in models]
    no_match = [categorized_results[m]["no_match"] for m in models]
    errors = [categorized_results[m]["error"] for m in models]
    
    # Print data for verification
    print("\n" + "="*80)
    print("DATA FOR PLOTTING (Atomic Positions):")
    for i, model in enumerate(models):
        print(f"{model}: Exact={exact_match[i]}, Partial={partial_match[i]}, No={no_match[i]}, Error={errors[i]}")
    print("="*80)
    
    # Set up the plot
    x = np.arange(len(models))
    width = 0.7
    
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(16, 7))
    
    # Plot 1: Absolute counts
    ax1.bar(x, exact_match, width, label='Exact Match (all atoms)', color='#2ecc71')
    ax1.bar(x, partial_match, width, bottom=exact_match, 
            label='Partial Match (some atoms)', color='#f39c12')
    ax1.bar(x, no_match, width, 
            bottom=[exact_match[i] + partial_match[i] for i in range(len(models))],
            label='No Match', color='#e74c3c')
    ax1.bar(x, errors, width,
            bottom=[exact_match[i] + partial_match[i] + no_match[i] for i in range(len(models))],
            label='Error', color='#95a5a6')
    
    ax1.set_xlabel('LLM Model', fontsize=12)
    ax1.set_ylabel('Number of Attempts', fontsize=12)
    ax1.set_title('Atomic Positions Matching: LLM vs MP\n(Tolerance: ±0.1 Å)', fontsize=14)
    ax1.set_xticks(x)
    ax1.set_xticklabels(models, rotation=45, ha='right', fontsize=10)
    ax1.legend(loc='upper right', fontsize=10)
    ax1.grid(axis='y', alpha=0.3)
    
    # Add value labels
    for i, (ex, par, nom, err) in enumerate(zip(exact_match, partial_match, no_match, errors)):
        if ex > 0:
            ax1.text(i, ex/2, str(ex), ha='center', va='center', fontsize=8, color='white', fontweight='bold')
        if par > 0:
            ax1.text(i, ex + par/2, str(par), ha='center', va='center', fontsize=8, color='white', fontweight='bold')
    
    # Plot 2: Percentages
    exact_pcts = [categorized_results[m]["exact_match_pct"] for m in models]
    partial_pcts = [categorized_results[m]["partial_match_pct"] for m in models]
    no_match_pcts = [categorized_results[m]["no_match_pct"] for m in models]
    error_pcts = [categorized_results[m]["error_pct"] for m in models]
    
    ax2.bar(x, exact_pcts, width, label='Exact Match', color='#2ecc71')
    ax2.bar(x, partial_pcts, width, bottom=exact_pcts, 
            label='Partial Match', color='#f39c12')
    ax2.bar(x, no_match_pcts, width, 
            bottom=[exact_pcts[i] + partial_pcts[i] for i in range(len(models))],
            label='No Match', color='#e74c3c')
    ax2.bar(x, error_pcts, width,
            bottom=[exact_pcts[i] + partial_pcts[i] + no_match_pcts[i] for i in range(len(models))],
            label='Error', color='#95a5a6')
    
    ax2.set_xlabel('LLM Model', fontsize=12)
    ax2.set_ylabel('Percentage (%)', fontsize=12)
    ax2.set_title('Relative Performance by Category', fontsize=14)
    ax2.set_xticks(x)
    ax2.set_xticklabels(models, rotation=45, ha='right', fontsize=10)
    ax2.legend(loc='upper right', fontsize=10)
    ax2.set_ylim(0, 100)
    ax2.grid(axis='y', alpha=0.3)
    
    # Add total count on top of bars
    for i, model in enumerate(models):
        total = categorized_results[model]["total"]
        ax2.text(i, 102, f'n={total}', ha='center', va='bottom', fontsize=9, fontweight='bold')
    
    plt.tight_layout()
    plt.savefig('llm_atomic_positions_matching.png', dpi=300, bbox_inches='tight')
    plt.show()

def get_sum_of_percentages(by_model, tolerance=0.1):
        """
        Returns a dictionary with model names and sum of correct percentages (as decimals).
    
        Example: If model has two records: 100% correct (1.0) and 50% correct (0.5),
             the result is 1.5
    
        Args:
        by_model: Dictionary with model names as keys and list of records as values
        tolerance: Maximum allowed distance in Ångströms
    
        Returns:
        Dictionary: {model_name: sum_of_percentages_as_decimal}
        """
        results = {}
    
        for model_name, records in by_model.items():
            total_percentage_sum = 0.0
        
            for record in records:
                # Skip if there's an error
                if record.get('error_message') and record.get('error_message').strip():
                    continue
            
                llm_positions = record.get('llm_atomic_positions', [])
                mp_positions = record.get('mp_atomic_positions', [])
            
                # Parse if they're strings
                if isinstance(llm_positions, str):
                    try:
                        import ast
                        llm_positions = ast.literal_eval(llm_positions)
                    except:
                        llm_positions = []
            
                if isinstance(mp_positions, str):
                    try:
                        import ast
                        mp_positions = ast.literal_eval(mp_positions)
                    except:
                        mp_positions = []
            
                if not llm_positions or not mp_positions:
                    continue
            
                # Count correct positions for this record
                correct = 0
                for llm_atom in llm_positions:
                    llm_pos = np.array(llm_atom.get('position', [0, 0, 0]))
                    llm_element = llm_atom.get('element')
                
                    for mp_atom in mp_positions:
                        if mp_atom.get('element') != llm_element:
                            continue
                    
                        mp_pos = np.array(mp_atom.get('position', [0, 0, 0]))
                        distance = np.linalg.norm(llm_pos - mp_pos)
                    
                        if distance <= tolerance:
                            correct += 1
                            break
            
                # Calculate percentage as decimal (e.g., 100% = 1.0, 50% = 0.5)
                total = len(llm_positions)
                percentage_decimal = (correct / total) if total > 0 else 0
                total_percentage_sum += percentage_decimal
        
            results[model_name] = total_percentage_sum
    
        return results


def normal():
    csv_file = "llm_crystal_benchmark_dataset.csv"
    by_model = group_by_llm_model(csv_file)
    points_dict={}
    for i in by_model:  # data is your list of dictionaries
        points_dict[i] = 0
    categorized_results, by_model = categorize_records(by_model)
    for i in categorized_results.keys():
        points_dict[i] = points_dict[i] + success_weight*(categorized_results[i]['success'] + dict_not_string*categorized_results[i]['dict_error'])
    #print(categorized_results)
    plot_stacked_bar_chart(categorized_results)
    #print(len(by_model['gpt-5.4-mini']))
    categorized_by_formula, by_model = categorize_by_formula_match(by_model)
    #print(len(by_model['gpt-5.4-mini']))
    for i in categorized_by_formula.keys():
        points_dict[i] = points_dict[i] + formula_weight*(categorized_by_formula[i]['exact_match'] + partial_match_factor*categorized_by_formula[i]['partial_match'])
    plot_formula_matching_chart(categorized_by_formula)
    categorized_group, by_model = categorize_by_space_group_match(by_model)
    for i in categorized_group.keys():
        points_dict[i] = points_dict[i] + space_group_weight*(categorized_group[i]['exact_match'])
    plot_space_group_matching_chart(categorized_group)
    #print(categorized_group)
    categorize_lattice, by_model = categorize_by_lattice_match(by_model, length_tol, angle_tol)
    for i in categorize_lattice.keys():
        points_dict[i] = points_dict[i] + lattice_param_weight*(categorize_lattice[i]['exact_match'] + sum(count * lattice_weights[key] for key, count in categorize_lattice[i]['partial_details'].items()))
    plot_lattice_matching_chart(categorize_lattice)
    categorized_by_position=get_sum_of_percentages(by_model, position_tolerance)
    #for i in categorized_by_position.keys():
    #    points_dict[i] = points_dict[i] + categorized_by_position[i]['exact_match'] + partial_position_factor*categorized_by_position[i]['partial_match']
    print(categorized_by_position)
    for i in categorized_by_position.keys():
        points_dict[i] = points_dict[i] + position_weight*categorized_by_position[i]


    #print(categorize_lattice)
    #plot_formula_matching_chart(categorized_by_formula)
    #plot_space_group_matching_chart(categorized_group)
    #plot_positions_matching_chart(categorized_by_position)
    print(points_dict)

    models = list(points_dict.keys())
    points = list(points_dict.values())
    
    # Sort by points (descending)
    sorted_indices = np.argsort(points)[::-1]
    models = [models[i] for i in sorted_indices]
    points = [points[i] for i in sorted_indices]
    
    # Create the plot
    plt.figure(figsize=(12, 6))
    
    # Create bars with different colors
    colors = plt.cm.viridis(np.linspace(0, 1, len(models)))
    bars = plt.bar(models, points, color=colors, edgecolor='black', linewidth=1)
    
    # Add value labels on top of bars
    for bar, point in zip(bars, points):
        plt.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 0.5, 
                 f'{point}', ha='center', va='bottom', fontsize=10, fontweight='bold')
    
    # Customize the chart
    plt.title("Performance of the models", fontsize=14, fontweight='bold')
    plt.xlabel("model name", fontsize=12)
    plt.ylabel("points", fontsize=12)
    plt.xticks(rotation=45, ha='right', fontsize=10)
    plt.grid(axis='y', alpha=0.3, linestyle='--')
    
    # Add y-axis grid lines
    plt.gca().yaxis.grid(True, alpha=0.3, linestyle='--')
    plt.gca().set_axisbelow(True)
    
    plt.tight_layout()
    plt.savefig('model_points_chart.png', dpi=300, bbox_inches='tight')
    plt.show()


if __name__ == "__main__":
    normal()
