# D06 prediction bound with the external strengths withheld

The native predictor and LightGBM 4.7.0 made 102 paired predictions under the existing [frozen contract](../../protocols/reference_contract/protocol.json). The largest possible average absolute-error advantage in either direction is **2.7373010811 MPa**. The contract requires the lower end of a two-sided 95% interval to exceed 3.5 MPa. These particular predictions cannot pass that criterion for any set of measured strengths. The contract and its margin remain fixed.

For a prediction pair $n_i,r_i$ and any actual strength $y_i$, the reverse triangle inequality gives

$$
|r_i-y_i|-|n_i-y_i| \leq |r_i-n_i|.
$$

There is one recipe per retained component. Averaging the right-hand side gives a label-independent upper bound on the paired mean. Subtracting the nonnegative interval half-width can only decrease that mean. The checker uses exact rational arithmetic on the stored binary values. At a 35 MPa threshold the decisions disagree for four recipes. The actual error, bias, false accepts, false rejections and best observed arm require the external labels. [Certificate](certificate.json)

The first prediction vector was committed at `c0b0d4d`. A second fresh execution reproduced both selected models and every prediction. Each arm had 253 training and 88 validation rows, four fits, the same CPU affinity, a 2 GiB memory cap and a 900-second limit. Host resource measurements are kept in the [first execution](predictions.json) and [repeat](repeat.json). The two development runs have local custody. A future independent test of a new model requires fresh held-out material. Commercial SmartMix performance and field batch quality remain open.

Run `python -B check.py` here for the offline numerical proof. To reproduce the predictions using the original owner archive, follow the [pinned installation](../../protocols/reference_contract/README.md) and run `python -B ../../protocols/reference_contract/evaluate.py predict $bundle --output $newPath`. The predictor receives only the seven ingredient masses, row IDs and group IDs. The two development executions left all evaluation strengths unscored.
