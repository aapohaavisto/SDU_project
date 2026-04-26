To run the code, run the python file eliminate.py.

The top of the file has the weights used by the model as parameters, these may be modified. 

This evaluation method focuses on the completeness of the predictions instead of comparing each category of the results one-by-one.
 The categories are evaluated in this order: run success, formula, space group, lattice params, atomic positions. After every comparison, the materials that the model does not predct successfully in that category are eliminated. (In the evaluation of model being succesfull, returning the chemical formula as dict instead of string is not considered a critica error)

The models score points based on correct predictions. The model with the most points is the best at predicting the complete structure of materials.

The model scores one point for every predicton that produces a result (pity-points for wrong prediction format, see below)

The models score 1 point for every correct formula, pity-points if the stoichiometry is wrong.
The models get one point for every correct space-group prediction.
Lattice parameters are considered correct if they are inside an error limit. The models score pity-points depending on how many (out of six) lattice parameters they get correct.
Positions are also considered correct if within a treshold. Every material scores one point if all the atoms in the unit cell are correct. Pity-points are assigned with the logic that points% = correct% as in half of the atoms correct gives 0.5 points etc.

Even if a material is eliminated, it can still score some points for the model if the model prediction is partially correct. The weights for these "pity-points" can be modified in the beginning of the eliminate,py file.

The default parameters are the following:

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

when run, the script produces a chart of the points to the file 'model_points_chart.png' in the same folder as the script is ran in.

The model also has weights to weigh the different descriptors. They all are set to 1 by default. If in an use case he correct prediction of the formula is super important, its weight can be set to a bigger number, e.g 5.

The results those weights produces for the models is the following:
gemini-2.5-flash: 130.25
gemini-2.5-pro: 133.01111111111112
gpt-5.4-mini: 111.01904761904763
gpt-5.4: 134.47777777777776
claude-sonnet-4-6: 160.91605616605617}

so claude is better by a margin, and gpt-mini is the worst. The rest are equal according to thus metric.

This metric was designed to capture the completeness of the prediction. The philosophy used was that even if every other metric is correct, if the atoms are wrong, the whole model is wrong etc. This logic can be applied for every descriptor category. 

The model is not best in helping to develop models, due to the materials being discarded from evaluation as soon as one descriptor is wrong. When developing LLM models, it would be helpful to know which parts the model got right and which wrong. 

With more time to develop this grading approach, several different grading schemes could be made side by side. The first addition would be the comparison of individual descriptor categories (as is done in the file project.py). 


  

