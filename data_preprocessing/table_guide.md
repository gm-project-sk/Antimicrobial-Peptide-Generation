# DBAASP table guide

[Searchable HTML guide](table_guide.html) · [Extraction instructions](README.md)

The 18 data tables hold 25,542 original records and their related observations. Four reports document the extraction. Each example column below is one real CSV row, shown vertically so you can read every field. Row numbers start at 1 after the header.

Use `dbaasp_id` to join tables. Most child tables add an index that starts at 1 under each parent. Structure indexes also restart by type. An italic *blank* marks a visibly empty CSV cell. Expand long values below each table to inspect the complete original text.

**Records and chemistry**

[Peptide records](#peptides) · [Chains in a complex](#peptide_components) · [Unusual amino acids](#unusual_amino_acids) · [Physicochemical properties](#physicochemical_properties) · [Chemical structures in text](#smiles)

**Measurements**

[Target activity measurements](#target_activities) · [Hemolysis and cytotoxicity](#hemolytic_cytotoxic_activities) · [Biofilm observations](#antibiofilm_activities) · [Combination experiments](#synergies)

**Bonds and structures**

[Bonds within one chain](#intrachain_bonds) · [Bonds between chains](#interchain_bonds) · [Metal coordination sites](#coordination_bonds) · [Structure references](#structures)

**Biological annotations**

[Broad target categories](#target_groups) · [Target objects and processes](#target_objects) · [Genes and source organisms](#source_genes) · [UniProt links](#uniprots) · [Publication links](#articles)

**Extraction reports**

[Table sizes](#summary) · [Source fields](#field_inventory) · [Blank CSV cells](#missing_values) · [Source annotations to review](#validation_issues)

## peptides

[peptides.csv](../dbaasp_data/extracted/peptides.csv) · 25,542 rows · 21 columns

**One row** — One original DBAASP record, including its name, sequence, reported length, terminal chemistry and annotation flags.

**Why keep it?** Start here to look up a peptide and join all related observations. Different IDs can have the same sequence.

Distinctin is a complex with an empty parent sequence. Look up its two chains in peptide_components. The second example is a monomer.

| Column | Meaning | Example A · row 1 | Example B · row 8 |
|---|---|---|---|
| `dbaasp_id` | DBAASP identifier of the parent record. Use this to join the exported tables. | <code>DBAASPR_1</code> | <code>DBAASPS_10</code> |
| `id` | Numeric identifier of the DBAASP peptide record. | <code>1</code> | <code>10</code> |
| `name` | Name assigned to this peptide by the original record. | <code>Distinctin</code> | *blank* |
| `major_name` | Additional primary name supplied by the source, when present. | *blank* | *blank* |
| `sequence_original` | The exact parent sequence. Uppercase and lowercase characters are preserved. | *blank* | <code>LFIFFF</code> |
| `sequence_length` | Length recorded by the source. A complex can have a reported length of zero and separate component sequences. | <code>0</code> | <code>6</code> |
| `complexity` | Source classification of the record as a monomer, multimer or multi-peptide entry. | <code>Multimer</code> | <code>Monomer</code> |
| `synthesis_type` | Source classification of peptide origin or production, such as synthetic or ribosomal. | <code>Ribosomal</code> | <code>Synthetic</code> |
| `n_terminus` | Recorded modification code for the start of the chain. | *blank* | *blank* |
| `c_terminus` | Recorded modification code for the end of the chain. | *blank* | <code>AMD</code> |
| `note_reference` | Free text associated with the source record’s references. | *blank* | *blank* |
| `url` | Link supplied by DBAASP to the original peptide card. | <code>https://dbaasp.org/peptide-card?id=DBAASPR_1</code> | <code>https://dbaasp.org/peptide-card?id=DBAASPS_10</code> |
| `has_lowercase_residues` | Whether the parent sequence contains at least one lowercase character. | <code>False</code> | <code>False</code> |
| `has_unusual_residues` | Whether the original record lists unusual amino acids. | <code>False</code> | <code>False</code> |
| `has_intrachain_bonds` | Whether there is any within-chain bond annotation. | <code>False</code> | <code>False</code> |
| `has_interchain_bonds` | Whether there is any between-chain bond annotation. | <code>True</code> | <code>False</code> |
| `has_coordination_bonds` | Whether the source lists any metal coordination annotations. | <code>False</code> | <code>False</code> |
| `has_pdb` | Whether the source record lists a PDB reference, even if the identifier is ambiguous. | <code>True</code> | <code>False</code> |
| `has_md_model` | Whether DBAASP provides model metadata. File availability is checked separately for PDB references. | <code>False</code> | <code>True</code> |
| `source_file` | Original JSON path relative to dbaasp_data. | <code>raw/records/1.json</code> | <code>raw/records/10.json</code> |
| `metadata_json` | JSON preserving original types, nulls, empty strings and nested or unexposed fields. Some displayed values also occur here. | 474 characters, see below | 791 characters, see below |

<details>
<summary>Example A · metadata_json</summary>

```
{"CTerminus":null,"NTerminus":null,"antibiofilmActivities":[],"cTerminus":null,"complexity":{"description":"","name":"Multimer"},"coordinationBonds":[],"hemoliticCytotoxicActivities":[],"id":1,"intrachainBonds":[],"majorName":"","nTerminus":null,"noteReference":"","physicoChemicalProperties":null,"pubChem":null,"sequence":"","sequenceLength":0,"sourceGenes":[],"structureModel":null,"synergies":[],"synthesisType":{"name":"Ribosomal"},"uniprots":[],"unusualAminoAcids":[]}
```

</details>

<details>
<summary>Example B · metadata_json</summary>

```
{"CTerminus":{"description":"Amide, NH2","molarMass":0.0,"name":"AMD","smiles":"N[*]","smilesImageUrl":"https://drive.google.com/thumbnail?id=1kgrv2JQirvX7vSPNPpNbVE4IU4Pvi3_H&sz=w1000"},"NTerminus":null,"antibiofilmActivities":[],"cTerminus":{"description":"Amide, NH2","molarMass":0.0,"name":"AMD","smiles":"N[*]","smilesImageUrl":"https://drive.google.com/thumbnail?id=1kgrv2JQirvX7vSPNPpNbVE4IU4Pvi3_H&sz=w1000"},"complexity":{"name":"Monomer"},"coordinationBonds":[],"hemoliticCytotoxicActivities":[],"id":10,"interchainBonds":[],"intrachainBonds":[],"majorName":"","monomers":[],"nTerminus":null,"name":"","noteReference":"","opms":[],"pdbs":[],"pubChem":null,"sequenceLength":6,"sourceGenes":[],"synergies":[],"synthesisType":{"name":"Synthetic"},"uniprots":[],"unusualAminoAcids":[]}
```

</details>

## peptide_components

[peptide_components.csv](../dbaasp_data/extracted/peptide_components.csv) · 1,467 rows · 7 columns

**One row** — One component as it appeared inside the parent’s monomer list.

**Why keep it?** Use the two DBAASP IDs to link a complex to its individual components. Measurements of the complex belong to the parent.

The two examples share the same parent. Each component has a different DBAASP ID and its own source record.

| Column | Meaning | Example A · row 1 | Example B · row 2 |
|---|---|---|---|
| `dbaasp_id` | DBAASP identifier of the parent record. Use this to join the exported tables. | <code>DBAASPR_1</code> | <code>DBAASPR_1</code> |
| `component_index` | One-based position of this entry in the original list for its parent. | <code>1</code> | <code>2</code> |
| `component_dbaasp_id` | The component’s own DBAASP identifier. Look this up in peptides.dbaasp_id. | <code>DBAASPR_16</code> | <code>DBAASPR_36</code> |
| `component_id` | Numeric peptide ID of the component. | <code>16</code> | <code>36</code> |
| `component_name` | Name reported for this constituent chain. | <code>Distinctin chain 1</code> | <code>Distinctin chain 2</code> |
| `component_sequence` | Sequence of this component, with its original capitalization. | <code>ENREVPPGFTALIKTLRKCKII</code> | <code>NLVSGLIEARKYLEQLHRKLKNCKV</code> |
| `metadata_json` | JSON preserving original types, nulls, empty strings and nested or unexposed fields. Some displayed values also occur here. | 14,890 characters, see below | 16,950 characters, see below |

<details>
<summary>Example A · metadata_json</summary>

```
{"CTerminus":null,"NTerminus":null,"antibiofilmActivities":[],"articles":[{"additional":"","authors":[{"description":"","name":"Batista CV"},{"description":"","name":"Scaloni A"},{"description":"","name":"Rigden DJ"},{"description":"","name":"Silva LR"},{"description":"","name":"Rodrigues Romero A"},{"description":"","name":"Dukor R"},{"description":"","name":"Sebben A"},{"description":"","name":"Talamo F"},{"description":"","name":"Bloch C"}],"id":35,"journal":{"description":"FEBS LETTERS","name":"FEBS Lett"},"pages":"85-89","pubmed":{"pubmedId":"11297740","pubmedUrl":"http://www.ncbi.nlm.nih.gov/pubmed/11297740"},"title":"A novel heterodimeric antimicrobial peptide from the tree-frog Phyllomedusa distincta","volume":"494","year":2001},{"additional":"","authors":[{"description":"","name":"Dalla Serra M"},{"description":"","name":"Cirioni O"},{"description":"","name":"Vitale RM"},{"description":"","name":"Renzone G"},{"description":"","name":"Coraiola M"},{"description":"","name":"Giacometti A"},{"description":"","name":"Potrich C"},{"description":"","name":"Baroni E"},{"description":"","name":"Guella G"},{"description":"","name":"Sanseverino M"},{"description":"","name":"De Luca S"},{"description":"","name":"Scalise G"},{"description":"","name":"Amodeo P"},{"description":"","name":"Scaloni A"}],"id":10805,"journal":{"description":"","name":"Biochemistry"},"pages":"7888-7899","pubmed":{"pubmedId":"18597491","pubmedUrl":"http://www.ncbi.nlm.nih.gov/pubmed/18597491"},"title":"Structural features of distinctin affecting peptide biological and biochemical properties.","volume":"47","year":2008}],"cTerminus":null,"complexity":{"name":"Monomer"},"coordinationBonds":[],"hemoliticCytotoxicActivities":[],"id":16,"interchainBonds":[],"intrachainBonds":[],"majorName":"","monomers":[],"nTerminus":null,"noteReference":"This peptide is a part of Dimer.\n","opms":[],"pdbs":[{"name":"1XKM_1","pdbFileUrl":"http://files.rcsb.org/view/1XKM_1.pdb","pdbUrl":"https://www.rcsb.org/structure/1XKM"}],"physicoChemicalProperties":[{"name":"ID","value":"ENREVPPGFTALIKTLRKCK"},{"name":"Normalized Hydrophobic Moment","value":"0.92"},{"name":"Normalized Hydrophobicity","value":"0.17"},{"name":"Net Charge","value":"3.00"},{"name":"Isoelectric Point","value":"10.43"},{"name":"Penetration Depth","value":"18"},{"name":"Tilt Angle","value":"121"},{"name":"Disordered Conformation Propensity","value":"0.05"},{"name":"Linear Moment","value":"0.21"},{"name":"Propensity to in vitro Aggregation","value":"67.42"},{"name":"Angle Subtended by the Hydrophobic Residues","value":"80.00"},{"name":"Amphiphilicity Index","value":"0.84"},{"name":"Propensity to PPII coil","value":"1.04"}],"pubChem":null,"sequenceLength":22,"smiles":[{"description":"This SMILES is generated based on the following tautomers:  || Arginine: C2 || You can find the tautomers' structures on the Help page.","id":7047468,"lastUpdatedAt":"2026-09-05T05:02:32.722422","manuallyEdited":false,"pubChemCid":null,"pubChemCidUrl":"http://pubchem.ncbi.nlm.nih.gov/compound/null","smiles":"CC[C@H](C)[C@H](NC(=O)[C@@H](NC(=O)[C@H](CCCCN)NC(=O)[C@H](CS)NC(=O)[C@H](CCCCN)NC(=O)[C@H](CCCNC(=N)N)NC(=O)[C@H](CC(C)C)NC(=O)[C@@H](NC(=O)[C@H](CCCCN)NC(=O)[C@@H](NC(=O)[C@H](CC(C)C)NC(=O)[C@H](C)NC(=O)[C@@H](NC(=O)[C@H](Cc1ccccc1)NC(=O)CNC(=O)[C@@H]1CCCN1C(=O)[C@@H]1CCCN1C(=O)[C@@H](NC(=O)[C@H](CCC(=O)O)NC(=O)[C@H](CCCNC(=N)N)NC(=O)[C@H](CC(N)=O)NC(=O)[C@@H](N)CCC(=O)O)C(C)C)[C@@H](C)O)[C@@H](C)CC)[C@@H](C)O)[C@@H](C)CC)C(=O)O","smilesImageUrl":"https://drive.google.com/thumbnail?id=1en4pdL20s768PcZGY3VwuJTpS1sLk-W9&sz=w1000"},{"description":"This SMILES is generated based on the following tautomers:  || Arginine: C1 || You can find the tautomers' structures on the Help page.","id":7047469,"lastUpdatedAt":"2026-09-05T05:02:32.726821","manuallyEdited":false,"pubChemCid":null,"pubChemCidUrl":"http://pubchem.ncbi.nlm.nih.gov/compound/null","smiles":"CC[C@H](C)[C@H](NC(=O)[C@@H](NC(=O)[C@H](CCCCN)NC(=O)[C@H](CS)NC(=O)[C@H](CCCCN)NC(=O)[C@H](CCCN=C(N)N)NC(=O)[C@H](CC(C)C)NC(=O)[C@@H](NC(=O)[C@H](CCCCN)NC(=O)[C@@H](NC(=O)[C@H](CC(C)C)NC(=O)[C@H](C)NC(=O)[C@@H](NC(=O)[C@H](Cc1ccccc1)NC(=O)CNC(=O)[C@@H]1CCCN1C(=O)[C@@H]1CCCN1C(=O)[C@@H](NC(=O)[C@H](CCC(=O)O)NC(=O)[C@H](CCCN=C(N)N)NC(=O)[C@H](CC(N)=O)NC(=O)[C@@H](N)CCC(=O)O)C(C)C)[C@@H](C)O)[C@@H](C)CC)[C@@H](C)O)[C@@H](C)CC)C(=O)O","smilesImageUrl":"https://drive.google.com/thumbnail?id=14vIdc9PDQ1FN1NMPn2qR-u4Ro0oBdIMv&sz=w1000"}],"sourceGenes":[{"chromLoc":null,"dblink":null,"gene":null,"id":26,"kingdom":{"name":"Animalia"},"locus":null,"note":null,"plasmid":null,"source":"Phyllomedusa distincta","subkingdom":"Eumetazoa"}],"structureModel":{"protocolDescription":" Peptide modeled in extended conformation prior to minimization and dynamics with AceMD.  TIP3P water/250 mM NaCl/310K/CHARMM22 CMAP.  For details see https://doi.org/10.1093/nar/gkv1174","protocolId":1,"representativeStructure":"representative_structure.png","secondaryStructure":"secondary_structure.png","selfConsistency":"self_consistency.png","trajectoryDCD":"trajectory_dcd.dcd","trajectoryPSF":"trajectory_psf.psf","trajectoryWithWaterDCD":"trajectory_with_water_dcd.dcd","trajectoryWithWaterPSF":"trajectory_with_water_psf.psf"},"synergies":[],"synthesisType":{"name":"Ribosomal"},"targetActivities":[{"activity":64.08845,"activityMeasureGroup":{"name":"MIC"},"activityMeasureValue":"MIC","cfu":"5E5","cfuGroup":{"name":"1E5 - 1E6"},"concentration":"1.58-25.33","id":66538,"ionicStrength":"","medium":{"description":"Mueller Hinton Broth","name":"MHB"},"note":"10 Clinical isolates","peptideId":16,"ph":"","reference":"2","saltType":"","targetSpecies":{"name":"Escherichia coli"},"unit":{"description":"","name":"µM"}},{"activity":128.1516,"activityMeasureGroup":{"name":"MBC"},"activityMeasureValue":"MBC","cfu":"5E5","cfuGroup":{"name":"1E5 - 1E6"},"concentration":"3.16-50.65","id":66541,"ionicStrength":"","medium":{"description":"Mueller Hinton Broth","name":"MHB"},"note":"10 Clinical isolates","peptideId":16,"ph":"","reference":"2","saltType":"","targetSpecies":{"name":"Escherichia coli"},"unit":{"description":"","name":"µM"}},{"activity":128.1516,"activityMeasureGroup":{"name":"MIC"},"activityMeasureValue":"MIC","cfu":"5E5","cfuGroup":{"name":"1E5 - 1E6"},"concentration":"1.58-50.65","id":66544,"ionicStrength":"","medium":{"description":"Mueller Hinton Broth","name":"MHB"},"note":"10 Clinical isolates","peptideId":16,"ph":"","reference":"2","saltType":"","targetSpecies":{"description":"","name":"Klebsiella pneumoniae"},"unit":{"description":"","name":"µM"}},{"activity":128.1516,"activityMeasureGroup":{"name":"MBC"},"activityMeasureValue":"MBC","cfu":"5E5","cfuGroup":{"name":"1E5 - 1E6"},"concentration":"3.16-50.65","id":66547,"ionicStrength":"","medium":{"description":"Mueller Hinton Broth","name":"MHB"},"note":"10 Clinical isolates","peptideId":16,"ph":"","reference":"2","saltType":"","targetSpecies":{"description":"","name":"Klebsiella pneumoniae"},"unit":{"description":"","name":"µM"}},{"activity":256.3032,"activityMeasureGroup":{"name":"MIC"},"activityMeasureValue":"MIC","cfu":"5E5","cfuGroup":{"name":"1E5 - 1E6"},"concentration":"3.16-101.30","id":66550,"ionicStrength":"","medium":{"description":"Mueller Hinton Broth","name":"MHB"},"note":"10 Clinical isolates","peptideId":16,"ph":"","reference":"2","saltType":"","targetSpecies":{"name":"Serratia marcescens"},"unit":{"description":"","name":"µM"}},{"activity":256.3032,"activityMeasureGroup":{"name":"MBC"},"activityMeasureValue":"MBC","cfu":"5E5","cfuGroup":{"name":"1E5 - 1E6"},"concentration":"3.16-101.30","id":66553,"ionicStrength":"","medium":{"description":"Mueller Hinton Broth","name":"MHB"},"note":"10 Clinical isolates","peptideId":16,"ph":"","reference":"2","saltType":"","targetSpecies":{"name":"Serratia marcescens"},"unit":{"description":"","name":"µM"}},{"activity":256.3032,"activityMeasureGroup":{"name":"MIC"},"activityMeasureValue":"MIC","cfu":"5E5","cfuGroup":{"name":"1E5 - 1E6"},"concentration":"6.33-101.30","id":66556,"ionicStrength":"","medium":{"description":"Mueller Hinton Broth","name":"MHB"},"note":"8 Clinical isolates","peptideId":16,"ph":"","reference":"2","saltType":"","targetSpecies":{"name":"Stenotrophomonas maltophilia"},"unit":{"description":"","name":"µM"}},{"activity":256.3032,"activityMeasureGroup":{"name":"MBC"},"activityMeasureValue":"MBC","cfu":"5E5","cfuGroup":{"name":"1E5 - 1E6"},"concentration":"6.33-101.30","id":66557,"ionicStrength":"","medium":{"description":"Mueller Hinton Broth","name":"MHB"},"note":"8 Clinical isolates","peptideId":16,"ph":"","reference":"2","saltType":"","targetSpecies":{"name":"Stenotrophomonas maltophilia"},"unit":{"description":"","name":"µM"}},{"activity":256.3032,"activityMeasureGroup":{"name":"MIC"},"activityMeasureValue":"MIC","cfu":"5E5","cfuGroup":{"name":"1E5 - 1E6"},"concentration":"6.33-101.30","id":66558,"ionicStrength":"","medium":{"description":"Mueller Hinton Broth","name":"MHB"},"note":"8 Clinical isolates","peptideId":16,"ph":"","reference":"2","saltType":"","targetSpecies":{"name":"Acinetobacter baumannii"},"unit":{"description":"","name":"µM"}},{"activity":256.3032,"activityMeasureGroup":{"name":"MBC"},"activityMeasureValue":"MBC","cfu":"5E5","cfuGroup":{"name":"1E5 - 1E6"},"concentration":"12.67-101.30","id":66559,"ionicStrength":"","medium":{"description":"Mueller Hinton Broth","name":"MHB"},"note":"8 Clinical isolates","peptideId":16,"ph":"","reference":"2","saltType":"","targetSpecies":{"name":"Acinetobacter baumannii"},"unit":{"description":"","name":"µM"}},{"activity":256.3032,"activityMeasureGroup":{"name":"MIC"},"activityMeasureValue":"MIC","cfu":"5E5","cfuGroup":{"name":"1E5 - 1E6"},"concentration":"6.33-101.30","id":66560,"ionicStrength":"","medium":{"description":"Mueller Hinton Broth","name":"MHB"},"note":"10 Clinical isolates","peptideId":16,"ph":"","reference":"2","saltType":"","targetSpecies":{"name":"Pseudomonas aeruginosa"},"unit":{"description":"","name":"µM"}},{"activity":256.3032,"activityMeasureGroup":{"name":"MBC"},"activityMeasureValue":"MBC","cfu":"5E5","cfuGroup":{"name":"1E5 - 1E6"},"concentration":"12.67-101.30","id":66563,"ionicStrength":"","medium":{"description":"Mueller Hinton Broth","name":"MHB"},"note":"10 Clinical isolates","peptideId":16,"ph":"","reference":"2","saltType":"","targetSpecies":{"name":"Pseudomonas aeruginosa"},"unit":{"description":"","name":"µM"}},{"activity":128.1516,"activityMeasureGroup":{"name":"MIC"},"activityMeasureValue":"MIC","cfu":"5E5","cfuGroup":null,"concentration":"1.58-50.65","id":66566,"ionicStrength":"","medium":{"description":"Mueller Hinton Broth","name":"MHB"},"note":"10 MSSA Clinical isolates","peptideId":16,"ph":"","reference":"2","saltType":"","targetSpecies":{"name":"Staphylococcus aureus"},"unit":{"description":"","name":"µM"}},{"activity":128.1516,"activityMeasureGroup":{"name":"MBC"},"activityMeasureValue":"MBC","cfu":"5E5","cfuGroup":{"name":"1E5 - 1E6"},"concentration":"3.16-50.65","id":66569,"ionicStrength":"","medium":{"description":"Mueller Hinton Broth","name":"MHB"},"note":"10 MSSA Clinical isolates","peptideId":16,"ph":"","reference":"2","saltType":"","targetSpecies":{"name":"Staphylococcus aureus"},"unit":{"description":"","name":"µM"}},{"activity":128.1516,"activityMeasureGroup":{"name":"MIC"},"activityMeasureValue":"MIC","cfu":"5E5","cfuGroup":{"name":"1E5 - 1E6"},"concentration":"1.58-50.65","id":66572,"ionicStrength":"","medium":{"description":"Mueller Hinton Broth","name":"MHB"},"note":"10 MRSA Clinical isolates","peptideId":16,"ph":"","reference":"2","saltType":"","targetSpecies":{"description":"","name":"Staphylococcus aureus MR"},"unit":{"description":"","name":"µM"}},{"activity":128.1516,"activityMeasureGroup":{"name":"MBC"},"activityMeasureValue":"MBC","cfu":"5E5","cfuGroup":{"name":"1E5 - 1E6"},"concentration":"3.16-50.65","id":66575,"ionicStrength":"","medium":{"description":"Mueller Hinton Broth","name":"MHB"},"note":"10 MRSA Clinical isolates","peptideId":16,"ph":"","reference":"2","saltType":"","targetSpecies":{"description":"","name":"Staphylococcus aureus MR"},"unit":{"description":"","name":"µM"}},{"activity":128.1516,"activityMeasureGroup":{"name":"MIC"},"activityMeasureValue":"MIC","cfu":"5E5","cfuGroup":{"name":"1E5 - 1E6"},"concentration":"1.58-50.65","id":66578,"ionicStrength":"","medium":{"description":"Mueller Hinton Broth","name":"MHB"},"note":"10 Clinical isolates","peptideId":16,"ph":"","reference":"2","saltType":"","targetSpecies":{"name":"Streptococcus pneumoniae"},"unit":{"description":"","name":"µM"}},{"activity":128.1516,"activityMeasureGroup":{"name":"MBC"},"activityMeasureValue":"MBC","cfu":"5E5","cfuGroup":{"name":"1E5 - 1E6"},"concentration":"3.16-50.65","id":66581,"ionicStrength":"","medium":{"description":"Mueller Hinton Broth","name":"MHB"},"note":"10 Clinical isolates","peptideId":16,"ph":"","reference":"2","saltType":"","targetSpecies":{"name":"Streptococcus pneumoniae"},"unit":{"description":"","name":"µM"}},{"activity":256.3032,"activityMeasureGroup":{"name":"MIC"},"activityMeasureValue":"MIC","cfu":"5E5","cfuGroup":{"name":"1E5 - 1E6"},"concentration":"6.33-101.30","id":66584,"ionicStrength":"","medium":{"description":"Mueller Hinton Broth","name":"MHB"},"note":"5 Clinical isolates","peptideId":16,"ph":"","reference":"2","saltType":"","targetSpecies":{"name":"Enterococcus faecium"},"unit":{"description":"","name":"µM"}},{"activity":256.3032,"activityMeasureGroup":{"name":"MBC"},"activityMeasureValue":"MBC","cfu":"5E5","cfuGroup":{"name":"1E5 - 1E6"},"concentration":"6.33-101.30","id":66585,"ionicStrength":"","medium":{"description":"Mueller Hinton Broth","name":"MHB"},"note":"5 Clinical isolates","peptideId":16,"ph":"","reference":"2","saltType":"","targetSpecies":{"name":"Enterococcus faecium"},"unit":{"description":"","name":"µM"}},{"activity":128.1516,"activityMeasureGroup":{"name":"MIC"},"activityMeasureValue":"MIC","cfu":"5E5","cfuGroup":{"name":"1E5 - 1E6"},"concentration":"1.58-50.65","id":66586,"ionicStrength":"","medium":{"description":"Mueller Hinton Broth","name":"MHB"},"note":"10 Clinical isolates","peptideId":16,"ph":"","reference":"2","saltType":"","targetSpecies":{"name":"Enterococcus faecalis"},"unit":{"description":"","name":"µM"}},{"activity":128.1516,"activityMeasureGroup":{"name":"MBC"},"activityMeasureValue":"MBC","cfu":"5E5","cfuGroup":{"name":"1E5 - 1E6"},"concentration":"3.16-50.65","id":66589,"ionicStrength":"","medium":{"description":"Mueller Hinton Broth","name":"MHB"},"note":"10 Clinical isolates","peptideId":16,"ph":"","reference":"2","saltType":"","targetSpecies":{"name":"Enterococcus faecalis"},"unit":{"description":"","name":"µM"}}],"targetGroups":[{"name":"Gram+"},{"name":"Gram-"}],"targetObjects":[{"name":"Lipid Bilayer"}],"uniprots":[],"unusualAminoAcids":[],"url":"https://dbaasp.org/peptide-card?id=DBAASPR_16"}
```

</details>

<details>
<summary>Example B · metadata_json</summary>

```
{"CTerminus":null,"NTerminus":null,"antibiofilmActivities":[],"articles":[{"additional":"","authors":[{"description":"","name":"Batista CV"},{"description":"","name":"Scaloni A"},{"description":"","name":"Rigden DJ"},{"description":"","name":"Silva LR"},{"description":"","name":"Rodrigues Romero A"},{"description":"","name":"Dukor R"},{"description":"","name":"Sebben A"},{"description":"","name":"Talamo F"},{"description":"","name":"Bloch C"}],"id":76,"journal":{"description":"FEBS LETTERS","name":"FEBS Lett"},"pages":"85-89","pubmed":{"pubmedId":"11297740","pubmedUrl":"http://www.ncbi.nlm.nih.gov/pubmed/11297740"},"title":"A novel heterodimeric antimicrobial peptide from the tree-frog Phyllomedusa distincta","volume":"494","year":2001},{"additional":"","authors":[{"description":"","name":"Dalla Serra M"},{"description":"","name":"Cirioni O"},{"description":"","name":"Vitale RM"},{"description":"","name":"Renzone G"},{"description":"","name":"Coraiola M"},{"description":"","name":"Giacometti A"},{"description":"","name":"Potrich C"},{"description":"","name":"Baroni E"},{"description":"","name":"Guella G"},{"description":"","name":"Sanseverino M"},{"description":"","name":"De Luca S"},{"description":"","name":"Scalise G"},{"description":"","name":"Amodeo P"},{"description":"","name":"Scaloni A"}],"id":10806,"journal":{"description":"","name":"Biochemistry"},"pages":"7888-7899","pubmed":{"pubmedId":"18597491","pubmedUrl":"http://www.ncbi.nlm.nih.gov/pubmed/18597491"},"title":"Structural features of distinctin affecting peptide biological and biochemical properties.","volume":"47","year":2008}],"cTerminus":null,"complexity":{"name":"Monomer"},"coordinationBonds":[],"hemoliticCytotoxicActivities":[],"id":36,"interchainBonds":[],"intrachainBonds":[],"majorName":"","monomers":[],"nTerminus":null,"noteReference":"This peptide is a part of Dimer.","opms":[],"pdbs":[{"name":"1XKM_2","pdbFileUrl":"http://files.rcsb.org/view/1XKM_2.pdb","pdbUrl":"https://www.rcsb.org/structure/1XKM"}],"physicoChemicalProperties":[{"name":"ID","value":"NLVSGLIEARKYLEQLHRKL"},{"name":"Normalized Hydrophobic Moment","value":"1.11"},{"name":"Normalized Hydrophobicity","value":"0.46"},{"name":"Net Charge","value":"4.00"},{"name":"Isoelectric Point","value":"10.37"},{"name":"Penetration Depth","value":"27"},{"name":"Tilt Angle","value":"42"},{"name":"Disordered Conformation Propensity","value":"-0.06"},{"name":"Linear Moment","value":"0.25"},{"name":"Propensity to in vitro Aggregation","value":"71.21"},{"name":"Angle Subtended by the Hydrophobic Residues","value":"80.00"},{"name":"Amphiphilicity Index","value":"1.20"},{"name":"Propensity to PPII coil","value":"0.94"}],"pubChem":null,"sequenceLength":25,"smiles":[{"description":"This SMILES is generated based on the following tautomers: || Histidine: HID || Arginine: C2 || You can find the tautomers' structures on the Help page.","id":7047470,"lastUpdatedAt":"2026-09-05T05:02:32.749422","manuallyEdited":false,"pubChemCid":"172652941","pubChemCidUrl":"http://pubchem.ncbi.nlm.nih.gov/compound/172652941","smiles":"CC[C@H](C)[C@H](NC(=O)[C@H](CC(C)C)NC(=O)CNC(=O)[C@H](CO)NC(=O)[C@@H](NC(=O)[C@H](CC(C)C)NC(=O)[C@@H](N)CC(N)=O)C(C)C)C(=O)N[C@@H](CCC(=O)O)C(=O)N[C@@H](C)C(=O)N[C@@H](CCCNC(=N)N)C(=O)N[C@@H](CCCCN)C(=O)N[C@@H](Cc1ccc(O)cc1)C(=O)N[C@@H](CC(C)C)C(=O)N[C@@H](CCC(=O)O)C(=O)N[C@@H](CCC(N)=O)C(=O)N[C@@H](CC(C)C)C(=O)N[C@@H](Cc1cnc[nH]1)C(=O)N[C@@H](CCCNC(=N)N)C(=O)N[C@@H](CCCCN)C(=O)N[C@@H](CC(C)C)C(=O)N[C@@H](CCCCN)C(=O)N[C@@H](CC(N)=O)C(=O)N[C@@H](CS)C(=O)N[C@@H](CCCCN)C(=O)N[C@H](C(=O)O)C(C)C","smilesImageUrl":"https://drive.google.com/thumbnail?id=1zh_2NPHLxhp0j5gLyHX9cR8qTvSVyi9r&sz=w1000"},{"description":"This SMILES is generated based on the following tautomers: || Histidine: HIE || Arginine: C1 || You can find the tautomers' structures on the Help page.","id":7047471,"lastUpdatedAt":"2026-09-05T05:02:32.753911","manuallyEdited":false,"pubChemCid":null,"pubChemCidUrl":"http://pubchem.ncbi.nlm.nih.gov/compound/null","smiles":"CC[C@H](C)[C@H](NC(=O)[C@H](CC(C)C)NC(=O)CNC(=O)[C@H](CO)NC(=O)[C@@H](NC(=O)[C@H](CC(C)C)NC(=O)[C@@H](N)CC(N)=O)C(C)C)C(=O)N[C@@H](CCC(=O)O)C(=O)N[C@@H](C)C(=O)N[C@@H](CCCN=C(N)N)C(=O)N[C@@H](CCCCN)C(=O)N[C@@H](Cc1ccc(O)cc1)C(=O)N[C@@H](CC(C)C)C(=O)N[C@@H](CCC(=O)O)C(=O)N[C@@H](CCC(N)=O)C(=O)N[C@@H](CC(C)C)C(=O)N[C@@H](Cc1c[nH]cn1)C(=O)N[C@@H](CCCN=C(N)N)C(=O)N[C@@H](CCCCN)C(=O)N[C@@H](CC(C)C)C(=O)N[C@@H](CCCCN)C(=O)N[C@@H](CC(N)=O)C(=O)N[C@@H](CS)C(=O)N[C@@H](CCCCN)C(=O)N[C@H](C(=O)O)C(C)C","smilesImageUrl":"https://drive.google.com/thumbnail?id=1Ib-bbobA8jha96HDXjCyWGcdygtudq_F&sz=w1000"},{"description":"This SMILES is generated based on the following tautomers: || Histidine: HIE || Arginine: C2 || You can find the tautomers' structures on the Help page.","id":7047472,"lastUpdatedAt":"2026-09-05T05:02:32.75814","manuallyEdited":false,"pubChemCid":null,"pubChemCidUrl":"http://pubchem.ncbi.nlm.nih.gov/compound/null","smiles":"CC[C@H](C)[C@H](NC(=O)[C@H](CC(C)C)NC(=O)CNC(=O)[C@H](CO)NC(=O)[C@@H](NC(=O)[C@H](CC(C)C)NC(=O)[C@@H](N)CC(N)=O)C(C)C)C(=O)N[C@@H](CCC(=O)O)C(=O)N[C@@H](C)C(=O)N[C@@H](CCCNC(=N)N)C(=O)N[C@@H](CCCCN)C(=O)N[C@@H](Cc1ccc(O)cc1)C(=O)N[C@@H](CC(C)C)C(=O)N[C@@H](CCC(=O)O)C(=O)N[C@@H](CCC(N)=O)C(=O)N[C@@H](CC(C)C)C(=O)N[C@@H](Cc1c[nH]cn1)C(=O)N[C@@H](CCCNC(=N)N)C(=O)N[C@@H](CCCCN)C(=O)N[C@@H](CC(C)C)C(=O)N[C@@H](CCCCN)C(=O)N[C@@H](CC(N)=O)C(=O)N[C@@H](CS)C(=O)N[C@@H](CCCCN)C(=O)N[C@H](C(=O)O)C(C)C","smilesImageUrl":"https://drive.google.com/thumbnail?id=1uDi3o9V0ur3P2env9C3FEHRQS6-2Apj7&sz=w1000"},{"description":"This SMILES is generated based on the following tautomers: || Histidine: HID || Arginine: C1 || You can find the tautomers' structures on the Help page.","id":7047473,"lastUpdatedAt":"2026-09-05T05:02:32.761879","manuallyEdited":false,"pubChemCid":null,"pubChemCidUrl":"http://pubchem.ncbi.nlm.nih.gov/compound/null","smiles":"CC[C@H](C)[C@H](NC(=O)[C@H](CC(C)C)NC(=O)CNC(=O)[C@H](CO)NC(=O)[C@@H](NC(=O)[C@H](CC(C)C)NC(=O)[C@@H](N)CC(N)=O)C(C)C)C(=O)N[C@@H](CCC(=O)O)C(=O)N[C@@H](C)C(=O)N[C@@H](CCCN=C(N)N)C(=O)N[C@@H](CCCCN)C(=O)N[C@@H](Cc1ccc(O)cc1)C(=O)N[C@@H](CC(C)C)C(=O)N[C@@H](CCC(=O)O)C(=O)N[C@@H](CCC(N)=O)C(=O)N[C@@H](CC(C)C)C(=O)N[C@@H](Cc1cnc[nH]1)C(=O)N[C@@H](CCCN=C(N)N)C(=O)N[C@@H](CCCCN)C(=O)N[C@@H](CC(C)C)C(=O)N[C@@H](CCCCN)C(=O)N[C@@H](CC(N)=O)C(=O)N[C@@H](CS)C(=O)N[C@@H](CCCCN)C(=O)N[C@H](C(=O)O)C(C)C","smilesImageUrl":"https://drive.google.com/thumbnail?id=1Mjbm3YohvqFYpn5rZMElsoM5uUXHB6MH&sz=w1000"}],"sourceGenes":[{"chromLoc":null,"dblink":null,"gene":null,"id":27,"kingdom":{"name":"Animalia"},"locus":null,"note":null,"plasmid":null,"source":"Phyllomedusa distincta","subkingdom":"Eumetazoa"}],"structureModel":{"protocolDescription":" Peptide modeled in extended conformation and then minimized with chiral restraints in NAMD ahead of unrestrained minimization and dynamics in AceMD.  TIP3P water/250 mM NaCl/310K/CHARMM36m.","protocolId":10,"representativeStructure":"representative_structure.png","secondaryStructure":"secondary_structure.png","selfConsistency":"self_consistency.png","trajectoryDCD":"trajectory_dcd.dcd","trajectoryPSF":"trajectory_psf.psf","trajectoryWithWaterDCD":"trajectory_with_water_dcd.dcd","trajectoryWithWaterPSF":"trajectory_with_water_psf.psf"},"synergies":[],"synthesisType":{"name":"Ribosomal"},"targetActivities":[{"activity":64.09141,"activityMeasureGroup":{"name":"MIC"},"activityMeasureValue":"MIC","cfu":"5E5","cfuGroup":{"name":"1E5 - 1E6"},"concentration":"1.35-21.67","id":66592,"ionicStrength":"","medium":{"description":"Mueller Hinton Broth","name":"MHB"},"note":"10 Clinical isolates","peptideId":36,"ph":"","reference":"2","saltType":"","targetSpecies":{"name":"Escherichia coli"},"unit":{"description":"","name":"µM"}},{"activity":128.18282,"activityMeasureGroup":{"name":"MBC"},"activityMeasureValue":"MBC","cfu":"5E5","cfuGroup":{"name":"1E5 - 1E6"},"concentration":"2.71-43.34","id":66595,"ionicStrength":"","medium":{"description":"Mueller Hinton Broth","name":"MHB"},"note":"10 Clinical isolates","peptideId":36,"ph":"","reference":"2","saltType":"","targetSpecies":{"name":"Escherichia coli"},"unit":{"description":"","name":"µM"}},{"activity":128.18282,"activityMeasureGroup":{"name":"MIC"},"activityMeasureValue":"MIC","cfu":"5E5","cfuGroup":{"name":"1E5 - 1E6"},"concentration":"1.35-43.34","id":66598,"ionicStrength":"","medium":{"description":"Mueller Hinton Broth","name":"MHB"},"note":"10 Clinical isolates","peptideId":36,"ph":"","reference":"2","saltType":"","targetSpecies":{"description":"","name":"Klebsiella pneumoniae"},"unit":{"description":"","name":"µM"}},{"activity":128.18282,"activityMeasureGroup":{"name":"MBC"},"activityMeasureValue":"MBC","cfu":"5E5","cfuGroup":{"name":"1E5 - 1E6"},"concentration":"2.71-43.34","id":66601,"ionicStrength":"","medium":{"description":"Mueller Hinton Broth","name":"MHB"},"note":"10 Clinical isolates","peptideId":36,"ph":"","reference":"2","saltType":"","targetSpecies":{"description":"","name":"Klebsiella pneumoniae"},"unit":{"description":"","name":"µM"}},{"activity":128.18282,"activityMeasureGroup":{"name":"MIC"},"activityMeasureValue":"MIC","cfu":"5E5","cfuGroup":{"name":"1E5 - 1E6"},"concentration":"2.71-43.34","id":66604,"ionicStrength":"","medium":{"description":"Mueller Hinton Broth","name":"MHB"},"note":"10 Clinical isolates","peptideId":36,"ph":"","reference":"2","saltType":"","targetSpecies":{"name":"Serratia marcescens"},"unit":{"description":"","name":"µM"}},{"activity":256.36563,"activityMeasureGroup":{"name":"MBC"},"activityMeasureValue":"MBC","cfu":"5E5","cfuGroup":{"name":"1E5 - 1E6"},"concentration":"2.71-86.68","id":66607,"ionicStrength":"","medium":{"description":"Mueller Hinton Broth","name":"MHB"},"note":"10 Clinical isolates","peptideId":36,"ph":"","reference":"2","saltType":"","targetSpecies":{"name":"Serratia marcescens"},"unit":{"description":"","name":"µM"}},{"activity":128.18282,"activityMeasureGroup":{"name":"MIC"},"activityMeasureValue":"MIC","cfu":"5E5","cfuGroup":{"name":"1E5 - 1E6"},"concentration":"5.42-43.34","id":66610,"ionicStrength":"","medium":{"description":"Mueller Hinton Broth","name":"MHB"},"note":"8 Clinical isolates","peptideId":36,"ph":"","reference":"2","saltType":"","targetSpecies":{"name":"Stenotrophomonas maltophilia"},"unit":{"description":"","name":"µM"}},{"activity":256.36563,"activityMeasureGroup":{"name":"MBC"},"activityMeasureValue":"MBC","cfu":"5E5","cfuGroup":{"name":"1E5 - 1E6"},"concentration":"5.42-86.68","id":66611,"ionicStrength":"","medium":{"description":"Mueller Hinton Broth","name":"MHB"},"note":"8 Clinical isolates","peptideId":36,"ph":"","reference":"2","saltType":"","targetSpecies":{"name":"Stenotrophomonas maltophilia"},"unit":{"description":"","name":"µM"}},{"activity":128.18282,"activityMeasureGroup":{"name":"MIC"},"activityMeasureValue":"MIC","cfu":"5E5","cfuGroup":{"name":"1E5 - 1E6"},"concentration":"5.42-43.34","id":66612,"ionicStrength":"","medium":{"description":"Mueller Hinton Broth","name":"MHB"},"note":"8 Clinical isolates","peptideId":36,"ph":"","reference":"2","saltType":"","targetSpecies":{"name":"Acinetobacter baumannii"},"unit":{"description":"","name":"µM"}},{"activity":256.36563,"activityMeasureGroup":{"name":"MBC"},"activityMeasureValue":"MBC","cfu":"5E5","cfuGroup":{"name":"1E5 - 1E6"},"concentration":"5.42-86.68","id":66613,"ionicStrength":"","medium":{"description":"Mueller Hinton Broth","name":"MHB"},"note":"8 Clinical isolates","peptideId":36,"ph":"","reference":"2","saltType":"","targetSpecies":{"name":"Acinetobacter baumannii"},"unit":{"description":"","name":"µM"}},{"activity":256.36563,"activityMeasureGroup":{"name":"MIC"},"activityMeasureValue":"MIC","cfu":"5E5","cfuGroup":{"name":"1E5 - 1E6"},"concentration":"5.42-86.68","id":66614,"ionicStrength":"","medium":{"description":"Mueller Hinton Broth","name":"MHB"},"note":"10 Clinical isolates","peptideId":36,"ph":"","reference":"2","saltType":"","targetSpecies":{"name":"Pseudomonas aeruginosa"},"unit":{"description":"","name":"µM"}},{"activity":256.36563,"activityMeasureGroup":{"name":"MBC"},"activityMeasureValue":"MBC","cfu":"5E5","cfuGroup":{"name":"1E5 - 1E6"},"concentration":"5.42-86.68","id":66617,"ionicStrength":"","medium":{"description":"Mueller Hinton Broth","name":"MHB"},"note":"10 Clinical isolates","peptideId":36,"ph":"","reference":"2","saltType":"","targetSpecies":{"name":"Pseudomonas aeruginosa"},"unit":{"description":"","name":"µM"}},{"activity":128.18282,"activityMeasureGroup":{"name":"MIC"},"activityMeasureValue":"MIC","cfu":"5E5","cfuGroup":null,"concentration":"1.35-43.34","id":66620,"ionicStrength":"","medium":{"description":"Mueller Hinton Broth","name":"MHB"},"note":"10 MSSA Clinical isolates","peptideId":36,"ph":"","reference":"2","saltType":"","targetSpecies":{"name":"Staphylococcus aureus"},"unit":{"description":"","name":"µM"}},{"activity":128.18282,"activityMeasureGroup":{"name":"MBC"},"activityMeasureValue":"MBC","cfu":"5E5","cfuGroup":{"name":"1E5 - 1E6"},"concentration":"2.71-43.34","id":66623,"ionicStrength":"","medium":{"description":"Mueller Hinton Broth","name":"MHB"},"note":"10 MSSA Clinical isolates","peptideId":36,"ph":"","reference":"2","saltType":"","targetSpecies":{"name":"Staphylococcus aureus"},"unit":{"description":"","name":"µM"}},{"activity":128.18282,"activityMeasureGroup":{"name":"MIC"},"activityMeasureValue":"MIC","cfu":"5E5","cfuGroup":{"name":"1E5 - 1E6"},"concentration":"1.35-43.34","id":66626,"ionicStrength":"","medium":{"description":"Mueller Hinton Broth","name":"MHB"},"note":"10 MRSA Clinical isolates","peptideId":36,"ph":"","reference":"2","saltType":"","targetSpecies":{"description":"","name":"Staphylococcus aureus MR"},"unit":{"description":"","name":"µM"}},{"activity":128.18282,"activityMeasureGroup":{"name":"MBC"},"activityMeasureValue":"MBC","cfu":"5E5","cfuGroup":{"name":"1E5 - 1E6"},"concentration":"2.71-43.34","id":66629,"ionicStrength":"","medium":{"description":"Mueller Hinton Broth","name":"MHB"},"note":"10 MRSA Clinical isolates","peptideId":36,"ph":"","reference":"2","saltType":"","targetSpecies":{"description":"","name":"Staphylococcus aureus MR"},"unit":{"description":"","name":"µM"}},{"activity":128.18282,"activityMeasureGroup":{"name":"MIC"},"activityMeasureValue":"MIC","cfu":"5E5","cfuGroup":{"name":"1E5 - 1E6"},"concentration":"1.35-43.34","id":66632,"ionicStrength":"","medium":{"description":"Mueller Hinton Broth","name":"MHB"},"note":"10 Clinical isolates","peptideId":36,"ph":"","reference":"2","saltType":"","targetSpecies":{"name":"Streptococcus pneumoniae"},"unit":{"description":"","name":"µM"}},{"activity":128.18282,"activityMeasureGroup":{"name":"MBC"},"activityMeasureValue":"MBC","cfu":"5E5","cfuGroup":{"name":"1E5 - 1E6"},"concentration":"2.71-43.34","id":66635,"ionicStrength":"","medium":{"description":"Mueller Hinton Broth","name":"MHB"},"note":"10 Clinical isolates","peptideId":36,"ph":"","reference":"2","saltType":"","targetSpecies":{"name":"Streptococcus pneumoniae"},"unit":{"description":"","name":"µM"}},{"activity":128.18282,"activityMeasureGroup":{"name":"MIC"},"activityMeasureValue":"MIC","cfu":"5E5","cfuGroup":{"name":"1E5 - 1E6"},"concentration":"5.42-43.34","id":66638,"ionicStrength":"","medium":{"description":"Mueller Hinton Broth","name":"MHB"},"note":"5 Clinical isolates","peptideId":36,"ph":"","reference":"2","saltType":"","targetSpecies":{"name":"Enterococcus faecium"},"unit":{"description":"","name":"µM"}},{"activity":256.36563,"activityMeasureGroup":{"name":"MBC"},"activityMeasureValue":"MBC","cfu":"5E5","cfuGroup":{"name":"1E5 - 1E6"},"concentration":"5.42-86.68","id":66639,"ionicStrength":"","medium":{"description":"Mueller Hinton Broth","name":"MHB"},"note":"5 Clinical isolates","peptideId":36,"ph":"","reference":"2","saltType":"","targetSpecies":{"name":"Enterococcus faecium"},"unit":{"description":"","name":"µM"}},{"activity":128.18282,"activityMeasureGroup":{"name":"MIC"},"activityMeasureValue":"MIC","cfu":"5E5","cfuGroup":{"name":"1E5 - 1E6"},"concentration":"1.35-43.34","id":66640,"ionicStrength":"","medium":{"description":"Mueller Hinton Broth","name":"MHB"},"note":"10 Clinical isolates","peptideId":36,"ph":"","reference":"2","saltType":"","targetSpecies":{"name":"Enterococcus faecalis"},"unit":{"description":"","name":"µM"}},{"activity":64.09141,"activityMeasureGroup":{"name":"MBC"},"activityMeasureValue":"MBC","cfu":"5E5","cfuGroup":{"name":"1E5 - 1E6"},"concentration":"2.71-21.67","id":66643,"ionicStrength":"","medium":{"description":"Mueller Hinton Broth","name":"MHB"},"note":"10 Clinical isolates","peptideId":36,"ph":"","reference":"2","saltType":"","targetSpecies":{"name":"Enterococcus faecalis"},"unit":{"description":"","name":"µM"}}],"targetGroups":[{"name":"Gram+"},{"name":"Gram-"}],"targetObjects":[{"name":"Lipid Bilayer"}],"uniprots":[],"unusualAminoAcids":[],"url":"https://dbaasp.org/peptide-card?id=DBAASPR_36"}
```

</details>

## unusual_amino_acids

[unusual_amino_acids.csv](../dbaasp_data/extracted/unusual_amino_acids.csv) · 14,595 rows · 9 columns

**One row** — One residue modification, with its original position and a chemical annotation.

**Why keep it?** Explain a placeholder in a sequence and check whether a representation preserves its meaning.

The modification code and the position serve different purposes. The position locates the annotation within that record.

| Column | Meaning | Example A · row 1 | Example B · row 3 |
|---|---|---|---|
| `dbaasp_id` | DBAASP identifier of the parent record. Use this to join the exported tables. | <code>DBAASPS_13</code> | <code>DBAASPS_81</code> |
| `modification_index` | One-based position of this entry in the original list for its parent. | <code>1</code> | <code>1</code> |
| `modification_id` | Identifier of the source’s unusual-residue annotation. | <code>7</code> | <code>21408</code> |
| `position` | Position reported in the source for this annotation. | <code>3</code> | <code>1</code> |
| `before_modification` | Original residue before modification, when recorded. | *blank* | *blank* |
| `modification_type` | Short name of the residue modification. | <code>1-NAL</code> | <code>7-NH2-C7</code> |
| `description` | Description supplied by DBAASP for this entry. | <code>1-Naphthyl-L-alanine, (S)-2-amino-3-(naphthalen-1-yl)propanoic acid</code> | <code>7-Aminoheptanoic acid</code> |
| `note` | Free-text note retained from this source entry. | *blank* | *blank* |
| `metadata_json` | JSON preserving original types, nulls, empty strings and nested or unexposed fields. Some displayed values also occur here. | 364 characters, see below | 298 characters, see below |

<details>
<summary>Example A · metadata_json</summary>

```
{"beforeModification":"","id":7,"modificationType":{"description":"1-Naphthyl-L-alanine, (S)-2-amino-3-(naphthalen-1-yl)propanoic acid","molarMass":0.0,"name":"1-NAL","pubchemCid":"2724883","smiles":"N[C@](CC1=CC=CC2=CC=CC=C21)([H])C(O)=O","smilesImageUrl":"https://drive.google.com/thumbnail?id=1MRlCkVP25TUdHtbCQEMfHG9xludUCI5f&sz=w1000"},"note":"","position":3}
```

</details>

<details>
<summary>Example B · metadata_json</summary>

```
{"beforeModification":"","id":21408,"modificationType":{"description":"7-Aminoheptanoic acid","molarMass":0.0,"name":"7-NH2-C7","pubchemCid":"13580","smiles":"O=C(CCCCCCN)O","smilesImageUrl":"https://drive.google.com/thumbnail?id=1zgLYHujouovOHmjHc7S9NpPCymxrYO_i&sz=w1000"},"note":"","position":1}
```

</details>

## physicochemical_properties

[physicochemical_properties.csv](../dbaasp_data/extracted/physicochemical_properties.csv) · 228,579 rows · 5 columns

**One row** — One named value supplied by DBAASP for a peptide.

**Why keep it?** Compare the distributions of recorded properties or identify missing descriptors. Use a consistent calculation method for comparisons.

These are two properties of the same peptide. The property named ID is a source label. Join with dbaasp_id.

| Column | Meaning | Example A · row 15 | Example B · row 17 |
|---|---|---|---|
| `dbaasp_id` | DBAASP identifier of the parent record. Use this to join the exported tables. | <code>DBAASPS_10</code> | <code>DBAASPS_10</code> |
| `property_index` | One-based position of this entry in the original list for its parent. | <code>2</code> | <code>4</code> |
| `property_name` | Name of the recorded descriptor or source property label. | <code>Normalized Hydrophobic Moment</code> | <code>Net Charge</code> |
| `property_value` | Value as supplied. Some properties contain text. | <code>0.41</code> | <code>1.00</code> |
| `metadata_json` | JSON preserving original types, nulls, empty strings and nested or unexposed fields. Some displayed values also occur here. | 2 characters, see below | 2 characters, see below |

<details>
<summary>Example A · metadata_json</summary>

```
{}
```

</details>

<details>
<summary>Example B · metadata_json</summary>

```
{}
```

</details>

## smiles

[smiles.csv](../dbaasp_data/extracted/smiles.csv) · 47,252 rows · 11 columns

**One row** — One SMILES representation and its source metadata. SMILES encodes atoms and chemical bonds as text.

**Why keep it?** Check chemical details that a sequence string alone can omit. A record can carry multiple SMILES strings.

Open a long value to read the complete chemical string. The numeric smiles_id identifies that annotation.

| Column | Meaning | Example A · row 10 | Example B · row 11 |
|---|---|---|---|
| `dbaasp_id` | DBAASP identifier of the parent record. Use this to join the exported tables. | <code>DBAASPS_10</code> | <code>DBAASPR_11</code> |
| `smiles_index` | One-based position of this entry in the original list for its parent. | <code>1</code> | <code>1</code> |
| `smiles_id` | Identifier of this chemical representation. | <code>7047454</code> | <code>7047455</code> |
| `smiles` | SMILES text specifying the molecule’s chemical structure. | 135 characters, see below | 532 characters, see below |
| `description` | Description supplied by DBAASP for this entry. | *blank* | 135 characters, see below |
| `manually_edited` | Whether the source marks this representation as manually edited. | <code>False</code> | <code>False</code> |
| `last_updated_at` | Update timestamp reported by DBAASP. | <code>2026-09-05T05:02:32.547625</code> | <code>2026-09-05T05:02:32.571234</code> |
| `pubchem_cid` | PubChem compound identifier when provided. | *blank* | <code>16202070</code> |
| `pubchem_url` | PubChem link from the source. A URL can be incomplete if the compound ID is missing. | <code>http://pubchem.ncbi.nlm.nih.gov/compound/null</code> | <code>http://pubchem.ncbi.nlm.nih.gov/compound/16202070</code> |
| `image_url` | Link to the source’s chemical depiction. | <code>https://drive.google.com/thumbnail?id=1aVLVy5UtuO6dEe-7BCWA5fPemzsJht3z&amp;sz=w1000</code> | <code>https://drive.google.com/thumbnail?id=1pcx9524IE7mBx7Ks-LElpFP0yr-Raa-W&amp;sz=w1000</code> |
| `metadata_json` | JSON preserving original types, nulls, empty strings and nested or unexposed fields. Some displayed values also occur here. | 74 characters, see below | 37 characters, see below |

<details>
<summary>Example A · smiles</summary>

```
CC[C@H](C)[C@H](NC(=O)[C@H](Cc1ccccc1)NC(=O)[C@@H](N)CC(C)C)C(=O)N[C@@H](Cc1ccccc1)C(=O)N[C@@H](Cc1ccccc1)C(=O)N[C@@H](Cc1ccccc1)C(N)=O
```

</details>

<details>
<summary>Example B · smiles</summary>

```
CC[C@H](C)[C@H](NC(=O)[C@H](C)NC(=O)[C@H](CCCNC(=N)N)NC(=O)[C@H](Cc1ccc(O)cc1)NC(=O)[C@H](CC(C)C)NC(=O)[C@H](CC(N)=O)NC(=O)[C@H](Cc1ccc(O)cc1)NC(=O)CNC(=O)[C@H](C)NC(=O)[C@@H](NC(=O)[C@@H](NC(=O)[C@@H](NC(=O)[C@H](CCCNC(=N)N)NC(=O)[C@@H](NC(=O)[C@@H](NC(=O)[C@H](CC(C)C)NC(=O)[C@@H]1CCCN1C(=O)[C@H](Cc1c[nH]c2ccccc12)NC(=O)[C@@H](NC(=O)[C@H](CCCNC(=N)N)NC(=O)[C@H](CCCCN)NC(=O)[C@@H](NC(=O)[C@@H](N)CCCNC(=N)N)C(C)C)C(C)C)C(C)C)[C@@H](C)CC)[C@@H](C)O)C(C)C)[C@@H](C)CC)C(=O)N[C@@H](CCCCN)C(=O)N[C@@H](CCCCN)C(=O)N[C@@H](CCCCN)C(=O)O
```

</details>

<details>
<summary>Example B · description</summary>

```
This SMILES is generated based on the following tautomers:  || Arginine: C2 || You can find the tautomers' structures on the Help page.
```

</details>

<details>
<summary>Example A · metadata_json</summary>

```
{"description":null,"id":7047454,"manuallyEdited":false,"pubChemCid":null}
```

</details>

<details>
<summary>Example B · metadata_json</summary>

```
{"id":7047455,"manuallyEdited":false}
```

</details>

## target_activities

[target_activities.csv](../dbaasp_data/extracted/target_activities.csv) · 197,338 rows · 20 columns

**One row** — One measurement against a recorded target, including the endpoint, assay conditions, concentration and source reference.

**Why keep it?** Identify which targets were tested and keep repeated observations separate. A test alone does not establish activity.

The same peptide and organism have an IC50 and an MIC record. In the MIC row, the reported interval 11-15 survives even though activity_raw holds 15.0.

| Column | Meaning | Example A · row 78 | Example B · row 79 |
|---|---|---|---|
| `dbaasp_id` | DBAASP identifier of the parent record. Use this to join the exported tables. | <code>DBAASPS_10</code> | <code>DBAASPS_10</code> |
| `activity_index` | One-based position of this entry in the original list for its parent. | <code>1</code> | <code>2</code> |
| `activity_id` | Source identifier of this observation within its activity collection. | <code>7</code> | <code>8</code> |
| `peptide_id` | Numeric parent ID recorded inside the annotation. Compare it with peptides.id. | <code>10</code> | <code>10</code> |
| `measure_group` | Broader endpoint group assigned by DBAASP. | <code>IC50</code> | <code>MIC</code> |
| `measure_value` | Exact endpoint label from the source. This can differ from the assigned group. | <code>IC50</code> | <code>MIC</code> |
| `concentration_raw` | Original concentration text, including ranges, inequalities and source formatting. | <code>6</code> | <code>11-15</code> |
| `unit_raw` | Unit reported alongside concentration_raw. | <code>µg/ml</code> | <code>µg/ml</code> |
| `reference` | Source citation text. It can refer to several local reference numbers and is not a PubMed ID. | <code>1</code> | <code>1</code> |
| `note` | Free-text note retained from this source entry. | *blank* | *blank* |
| `target_original` | Target name as recorded, including the strain designation when present. | <code>Staphylococcus aureus</code> | <code>Staphylococcus aureus</code> |
| `target_description` | Additional details attached to the target name. | *blank* | *blank* |
| `medium` | Reported assay medium. | <code>MHB</code> | <code>MHB</code> |
| `cfu` | Reported colony-forming unit annotation, retained as text. | <code>1E5-5E5</code> | <code>1E5-5E5</code> |
| `cfu_group` | The broader group assigned to the colony-forming unit annotation. | <code>1E5 - 1E6</code> | <code>1E5 - 1E6</code> |
| `activity_raw` | Separate numeric activity field supplied by DBAASP. The source may store a different value from concentration_raw. | <code>6.0</code> | <code>15.0</code> |
| `pH` | Reported acidity or alkalinity of the assay environment. | *blank* | *blank* |
| `ionic_strength` | Ionic strength annotation from the source observation. | *blank* | *blank* |
| `salt_condition` | Salt type or condition recorded for the observation. | *blank* | *blank* |
| `metadata_json` | JSON preserving original types, nulls, empty strings and nested or unexposed fields. Some displayed values also occur here. | 328 characters, see below | 311 characters, see below |

<details>
<summary>Example A · metadata_json</summary>

```
{"activity":6.0,"activityMeasureGroup":{"description":"","name":"IC50"},"cfuGroup":{"name":"1E5 - 1E6"},"id":7,"ionicStrength":"","medium":{"description":"Mueller Hinton Broth","name":"MHB"},"note":"","peptideId":10,"ph":"","saltType":"","targetSpecies":{"name":"Staphylococcus aureus"},"unit":{"description":"","name":"µg/ml"}}
```

</details>

<details>
<summary>Example B · metadata_json</summary>

```
{"activity":15.0,"activityMeasureGroup":{"name":"MIC"},"cfuGroup":{"name":"1E5 - 1E6"},"id":8,"ionicStrength":"","medium":{"description":"Mueller Hinton Broth","name":"MHB"},"note":"","peptideId":10,"ph":"","saltType":"","targetSpecies":{"name":"Staphylococcus aureus"},"unit":{"description":"","name":"µg/ml"}}
```

</details>

## hemolytic_cytotoxic_activities

[hemolytic_cytotoxic_activities.csv](../dbaasp_data/extracted/hemolytic_cytotoxic_activities.csv) · 23,692 rows · 16 columns

**One row** — One reported effect on a cell type, including the exact endpoint and its broader group.

**Why keep it?** Distinguish red-cell lysis from other cell effects. This table is the source for later HC50 review.

The same peptide has a hemolysis observation for human red blood cells and a cell-death observation for a kidney cell line. These endpoints should stay separate.

| Column | Meaning | Example A · row 2 | Example B · row 3 |
|---|---|---|---|
| `dbaasp_id` | DBAASP identifier of the parent record. Use this to join the exported tables. | <code>DBAASPR_11</code> | <code>DBAASPR_11</code> |
| `activity_index` | One-based position of this entry in the original list for its parent. | <code>1</code> | <code>2</code> |
| `activity_id` | Source identifier of this observation within its activity collection. | <code>8</code> | <code>9</code> |
| `peptide_id` | Numeric parent ID recorded inside the annotation. Compare it with peptides.id. | <code>11</code> | <code>11</code> |
| `measure_group` | Broader endpoint group assigned by DBAASP. | <code>50-60% Hemolysis</code> | <code>50% Cell death</code> |
| `measure_value` | Exact endpoint label from the source. This can differ from the assigned group. | <code>50% Hemolysis</code> | <code>50% Cell death</code> |
| `concentration_raw` | Original concentration text, including ranges, inequalities and source formatting. | <code>6 </code> | <code>15</code> |
| `unit_raw` | Unit reported alongside concentration_raw. | <code>µM</code> | <code>µM</code> |
| `reference` | Source citation text. It can refer to several local reference numbers and is not a PubMed ID. | <code>1</code> | <code>1</code> |
| `note` | Free-text note retained from this source entry. | *blank* | *blank* |
| `activity_raw` | Separate numeric activity field supplied by DBAASP. The source may store a different value from concentration_raw. | <code>18.8757</code> | <code>47.18925</code> |
| `pH` | Reported acidity or alkalinity of the assay environment. | *blank* | *blank* |
| `ionic_strength` | Ionic strength annotation from the source observation. | *blank* | *blank* |
| `salt_condition` | Salt type or condition recorded for the observation. | *blank* | *blank* |
| `target_cell` | Cell type whose response was recorded. | <code>Human erythrocytes</code> | <code>Madin-Darby canine kidney cells</code> |
| `metadata_json` | JSON preserving original types, nulls, empty strings and nested or unexposed fields. Some displayed values also occur here. | 233 characters, see below | 262 characters, see below |

<details>
<summary>Example A · metadata_json</summary>

```
{"activity":18.8757,"activityMeasureForLysisGroup":{"name":"50-60% Hemolysis"},"id":8,"ionicStrength":"","note":"","peptideId":11,"ph":"","saltType":"","targetCell":{"name":"Human erythrocytes"},"unit":{"description":"","name":"µM"}}
```

</details>

<details>
<summary>Example B · metadata_json</summary>

```
{"activity":47.18925,"activityMeasureForLysisGroup":{"description":"","name":"50% Cell death"},"id":9,"ionicStrength":"","note":"","peptideId":11,"ph":"","saltType":"","targetCell":{"name":"Madin-Darby canine kidney cells"},"unit":{"description":"","name":"µM"}}
```

</details>

## antibiofilm_activities

[antibiofilm_activities.csv](../dbaasp_data/extracted/antibiofilm_activities.csv) · 2,606 rows · 16 columns

**One row** — One observation from a biofilm experiment, with its target and assay context.

**Why keep it?** Keep biofilm endpoints separate from growth measurements. This matters if the project later includes biofilms.

The reported percentages differ even though both belong to the same broader inhibition group.

| Column | Meaning | Example A · row 1 | Example B · row 2 |
|---|---|---|---|
| `dbaasp_id` | DBAASP identifier of the parent record. Use this to join the exported tables. | <code>DBAASPS_102</code> | <code>DBAASPS_102</code> |
| `activity_index` | One-based position of this entry in the original list for its parent. | <code>1</code> | <code>2</code> |
| `activity_id` | Source identifier of this observation within its activity collection. | <code>516</code> | <code>517</code> |
| `peptide_id` | Numeric parent ID recorded inside the annotation. Compare it with peptides.id. | <code>102</code> | <code>102</code> |
| `measure_group` | Broader endpoint group assigned by DBAASP. | <code>80-90% Inhibition</code> | <code>80-90% Inhibition</code> |
| `measure_value` | Exact endpoint label from the source. This can differ from the assigned group. | <code>83% Inhibition</code> | <code>84% Inhibition</code> |
| `concentration_raw` | Original concentration text, including ranges, inequalities and source formatting. | <code>0.38</code> | <code>0.38</code> |
| `unit_raw` | Unit reported alongside concentration_raw. | <code>µg/ml</code> | <code>µg/ml</code> |
| `reference` | Source citation text. It can refer to several local reference numbers and is not a PubMed ID. | <code>4</code> | <code>4</code> |
| `note` | Free-text note retained from this source entry. | *blank* | *blank* |
| `target_original` | Target name as recorded, including the strain designation when present. | <code>Escherichia coli MG1655</code> | <code>Staphylococcus aureus 15981</code> |
| `target_description` | Additional details attached to the target name. | *blank* | *blank* |
| `medium` | Reported assay medium. | <code>M63-G</code> | <code>M63-G</code> |
| `cfu` | Reported colony-forming unit annotation, retained as text. | *blank* | *blank* |
| `cfu_group` | The broader group assigned to the colony-forming unit annotation. | *blank* | *blank* |
| `metadata_json` | JSON preserving original types, nulls, empty strings and nested or unexposed fields. Some displayed values also occur here. | 279 characters, see below | 300 characters, see below |

<details>
<summary>Example A · metadata_json</summary>

```
{"activityMeasureGroup":{"name":"80-90% Inhibition"},"cfu":"","cfuGroup":null,"id":516,"medium":{"description":"M63 minimal medium with glucose","name":"M63-G"},"note":"","peptideId":102,"targetSpecies":{"name":"Escherichia coli MG1655"},"unit":{"description":"","name":"µg/ml"}}
```

</details>

<details>
<summary>Example B · metadata_json</summary>

```
{"activityMeasureGroup":{"name":"80-90% Inhibition"},"cfu":"","cfuGroup":null,"id":517,"medium":{"description":"M63 minimal medium with glucose","name":"M63-G"},"note":"","peptideId":102,"targetSpecies":{"description":"","name":"Staphylococcus aureus 15981"},"unit":{"description":"","name":"µg/ml"}}
```

</details>

## synergies

[synergies.csv](../dbaasp_data/extracted/synergies.csv) · 5,617 rows · 16 columns

**One row** — One reported combination of a peptide and a partner agent for a target.

**Why keep it?** Distinguish combination evidence from measurements of a peptide alone. The partner may be a compound without a database ID.

Both rows refer to one peptide and target, but the partner agent changes. The source provides separate activity fields and an interaction index.

| Column | Meaning | Example A · row 1 | Example B · row 2 |
|---|---|---|---|
| `dbaasp_id` | DBAASP identifier of the parent record. Use this to join the exported tables. | <code>DBAASPR_37</code> | <code>DBAASPR_37</code> |
| `synergy_index` | One-based position of this entry in the original list for its parent. | <code>1</code> | <code>2</code> |
| `synergy_id` | Identifier of the source combination annotation. | <code>988</code> | <code>989</code> |
| `peptide_id` | Numeric parent ID recorded inside the annotation. Compare it with peptides.id. | <code>37</code> | <code>37</code> |
| `target_original` | Target name as recorded, including the strain designation when present. | <code>Escherichia coli DSM 498</code> | <code>Escherichia coli DSM 498</code> |
| `measure_group` | Broader endpoint group assigned by DBAASP. | <code>MIC</code> | <code>MIC</code> |
| `unit_raw` | Unit supplied for the activity fields of this combination. | <code>µg/ml</code> | <code>µg/ml</code> |
| `antibiotic_id` | Source ID of the partner agent, if supplied. | *blank* | *blank* |
| `antibiotic_name` | Name of the partner compound or agent. | <code>AgNO3</code> | <code>Ag nanoparticles (AgNP)</code> |
| `antibiotic_activity` | Activity of the partner alone, as recorded. | <code>8-16</code> | <code>64</code> |
| `peptide_activity` | Activity of the peptide alone, as recorded. | <code>8-16</code> | <code>8-16</code> |
| `peptide_antibiotic_activity` | Source field peptideAntibioticActivity for the combination. Kept separately from the reverse field. | *blank* | *blank* |
| `antibiotic_peptide_activity` | Source field antibioticPeptideActivity for the combination. Kept in its original form. | *blank* | *blank* |
| `fici` | Fractional inhibitory concentration index reported for the combination. | <code>0.67</code> | <code>1.00</code> |
| `reference` | Source citation text. It can refer to several local reference numbers and is not a PubMed ID. | <code>12</code> | <code>12</code> |
| `metadata_json` | JSON preserving original types, nulls, empty strings and nested or unexposed fields. Some displayed values also occur here. | 278 characters, see below | 278 characters, see below |

<details>
<summary>Example A · metadata_json</summary>

```
{"activityMeasureGroup":{"name":"MIC"},"antibioticId":null,"antibioticPeptideActivity":"","id":988,"peptideAntibioticActivity":"","peptideId":37,"targetSpecie":{"description":"Escherichia coli DSM 498","name":"Escherichia coli DSM 498"},"unit":{"description":"","name":"µg/ml"}}
```

</details>

<details>
<summary>Example B · metadata_json</summary>

```
{"activityMeasureGroup":{"name":"MIC"},"antibioticId":null,"antibioticPeptideActivity":"","id":989,"peptideAntibioticActivity":"","peptideId":37,"targetSpecie":{"description":"Escherichia coli DSM 498","name":"Escherichia coli DSM 498"},"unit":{"description":"","name":"µg/ml"}}
```

</details>

## intrachain_bonds

[intrachain_bonds.csv](../dbaasp_data/extracted/intrachain_bonds.csv) · 8,711 rows · 10 columns

**One row** — One link involving two positions on the same peptide chain.

**Why keep it?** Check whether sequence order alone describes the peptide. This is useful when defining a linear dataset.

DSB designates a disulfide bond. AMD in bond_type designates an amide bond. A zero position in some records can signify a terminal or unknown site.

| Column | Meaning | Example A · row 1 | Example B · row 6 |
|---|---|---|---|
| `dbaasp_id` | DBAASP identifier of the parent record. Use this to join the exported tables. | <code>DBAASPR_57</code> | <code>DBAASPS_105</code> |
| `bond_index` | One-based position of this entry in the original list for its parent. | <code>1</code> | <code>1</code> |
| `bond_id` | Identifier of this bond annotation in its source collection. | <code>12</code> | <code>23</code> |
| `bond_type` | Code for the chemical bond, such as DSB or AMD. | <code>DSB</code> | <code>AMD</code> |
| `chain_participating` | Code for the participating groups, such as side chain to side chain (SSB). | <code>SSB</code> | <code>MMB</code> |
| `bond_note` | Original note that can clarify a special or unknown bond position. | *blank* | *blank* |
| `cycle_type` | DBAASP code for the recorded cycle category. | <code>CST</code> | <code>NCB</code> |
| `position_1` | First reported bond endpoint. Zero can mark a special or undefined position. | <code>3</code> | <code>1</code> |
| `position_2` | Second reported bond endpoint. Check the original note for special positions. | <code>34</code> | <code>8</code> |
| `metadata_json` | JSON preserving original types, nulls, empty strings and nested or unexposed fields. Some displayed values also occur here. | 278 characters, see below | 286 characters, see below |

<details>
<summary>Example A · metadata_json</summary>

```
{"chainParticipating":{"description":"Sidechain-Sidechain Bond","id":2,"name":"SSB"},"cycleType":{"description":"Cystine","id":4,"intraChainBondTypeId":0,"name":"CST"},"id":12,"note":null,"position1":3,"position2":34,"type":{"description":"Disulfide Bond","id":58,"name":"DSB"}}
```

</details>

<details>
<summary>Example B · metadata_json</summary>

```
{"chainParticipating":{"description":"Mainchain-Mainchain Bond","id":1,"name":"MMB"},"cycleType":{"description":"N–C-termini bond","id":11,"intraChainBondTypeId":0,"name":"NCB"},"id":23,"note":null,"position1":1,"position2":8,"type":{"description":"Amide Bond","id":26139,"name":"AMD"}}
```

</details>

## interchain_bonds

[interchain_bonds.csv](../dbaasp_data/extracted/interchain_bonds.csv) · 610 rows · 12 columns

**One row** — One reported bond between components of a complex.

**Why keep it?** Explain how different chains are connected. To identify the actual components, use peptide_components.

For Distinctin the positions are 19 and 23. Its component record numbers are 16 and 36. These are two different sets of numbers.

| Column | Meaning | Example A · row 1 | Example B · row 2 |
|---|---|---|---|
| `dbaasp_id` | DBAASP identifier of the parent record. Use this to join the exported tables. | <code>DBAASPR_1</code> | <code>DBAASPR_3</code> |
| `bond_index` | One-based position of this entry in the original list for its parent. | <code>1</code> | <code>1</code> |
| `bond_id` | Identifier of this bond annotation in its source collection. | <code>50</code> | <code>51</code> |
| `bond_type` | Code for the chemical bond, such as DSB or AMD. | <code>DSB</code> | <code>DSB</code> |
| `chain_participating` | Code for the participating groups, such as side chain to side chain (SSB). | <code>SSB</code> | <code>SSB</code> |
| `bond_note` | Original note that can clarify a special or unknown bond position. | *blank* | *blank* |
| `chain_1` | Reported bond position on component 1, when present. Component IDs are in peptide_components. | <code>19</code> | <code>9</code> |
| `chain_2` | Reported bond position on component 2, when present. Component IDs are in peptide_components. | <code>23</code> | <code>12</code> |
| `chain_3` | Reported bond position on component 3, when present. Component IDs are in peptide_components. | *blank* | *blank* |
| `chain_4` | Reported bond position on component 4, when present. Component IDs are in peptide_components. | *blank* | *blank* |
| `participating_in_cycle` | Source annotation for whether this connection participates in a cycle. | <code>no</code> | <code>no</code> |
| `metadata_json` | JSON preserving original types, nulls, empty strings and nested or unexposed fields. Some displayed values also occur here. | 219 characters, see below | 218 characters, see below |

<details>
<summary>Example A · metadata_json</summary>

```
{"chain1":19,"chain2":23,"chain3":null,"chain4":null,"chainParticipating":{"description":"Sidechain-Sidechain Bond","id":2,"name":"SSB"},"id":50,"note":"","type":{"description":"Disulfide Bond","id":20510,"name":"DSB"}}
```

</details>

<details>
<summary>Example B · metadata_json</summary>

```
{"chain1":9,"chain2":12,"chain3":null,"chain4":null,"chainParticipating":{"description":"Sidechain-Sidechain Bond","id":2,"name":"SSB"},"id":51,"note":"","type":{"description":"Disulfide Bond","id":20510,"name":"DSB"}}
```

</details>

## coordination_bonds

[coordination_bonds.csv](../dbaasp_data/extracted/coordination_bonds.csv) · 358 rows · 10 columns

**One row** — One chemical group participating in a coordination annotation with a metal.

**Why keep it?** Identify metal interactions that the ordinary sequence representation leaves out.

Both entries have bond_number 1. Counting the rows as distinct coordination bonds would overcount.

| Column | Meaning | Example A · row 1 | Example B · row 2 |
|---|---|---|---|
| `dbaasp_id` | DBAASP identifier of the parent record. Use this to join the exported tables. | <code>DBAASPR_15</code> | <code>DBAASPR_15</code> |
| `bond_index` | One-based position of this entry in the original list for its parent. | <code>1</code> | <code>2</code> |
| `bond_id` | Identifier of this bond annotation in its source collection. | <code>34</code> | <code>35</code> |
| `peptide_id` | Numeric parent ID recorded inside the annotation. Compare it with peptides.id. | <code>15</code> | <code>15</code> |
| `bond_number` | Source grouping number. Several participating sites can share it within one parent. | <code>1</code> | <code>1</code> |
| `group` | Chemical group involved at this site. | <code>Amine</code> | <code>Amide</code> |
| `metal_ions` | Metal ion notation supplied by DBAASP. | <code>Cu+2</code> | <code>Cu+2</code> |
| `position` | Position reported in the source for this annotation. | <code>1</code> | <code>2</code> |
| `reference` | Source citation text. It can refer to several local reference numbers and is not a PubMed ID. | <code>12</code> | <code>12</code> |
| `metadata_json` | JSON preserving original types, nulls, empty strings and nested or unexposed fields. Some displayed values also occur here. | 56 characters, see below | 56 characters, see below |

<details>
<summary>Example A · metadata_json</summary>

```
{"bondNumber":1,"id":34,"peptideId":15,"positionOfAa":1}
```

</details>

<details>
<summary>Example B · metadata_json</summary>

```
{"bondNumber":1,"id":35,"peptideId":15,"positionOfAa":2}
```

</details>

## structures

[structures.csv](../dbaasp_data/extracted/structures.csv) · 10,077 rows · 21 columns

**One row** — One Protein Data Bank (PDB) or Orientations of Proteins in Membranes (OPM) reference, or one DBAASP model annotation.

**Why keep it?** Determine whether a structure has a local coordinate file or only source metadata.

Indexing restarts for each type. Only resolved PDB references have a local availability check. A model filename alone does not establish that the file was downloaded.

| Column | Meaning | Example A · row 1 | Example B · row 3 |
|---|---|---|---|
| `dbaasp_id` | DBAASP identifier of the parent record. Use this to join the exported tables. | <code>DBAASPR_1</code> | <code>DBAASPS_10</code> |
| `structure_index` | One-based position within this structure type for the parent peptide. | <code>1</code> | <code>1</code> |
| `structure_type` | Reference collection. PDB, OPM and DBAASP_model have separate index sequences. | <code>PDB</code> | <code>DBAASP_model</code> |
| `pdb_id` | Unambiguous PDB accession inferred from the supplied references, if available. | <code>1XKM</code> | *blank* |
| `pdb_candidates_json` | All PDB identifiers detected in the source name and URLs, encoded as a JSON array. | <code>["1XKM"]</code> | *blank* |
| `local_path` | Path to a matched local CIF coordinate file relative to dbaasp_data. | <code>raw/pdb/1XKM.cif</code> | *blank* |
| `file_available` | Local CIF check for a resolved PDB entry. Blank means the check did not apply. | <code>True</code> | *blank* |
| `name` | Source reference label for PDB or OPM. It may contain a suffix. | <code>1XKM</code> | *blank* |
| `pdb_url` | Source link to the PDB entry. | <code>https://www.rcsb.org/structure/1XKM</code> | *blank* |
| `pdb_file_url` | PDB file URL supplied by the source. The local download may use CIF format. | <code>http://files.rcsb.org/view/1XKM.pdb</code> | *blank* |
| `opm_url` | Source link to the OPM reference. | *blank* | *blank* |
| `protocol_id` | DBAASP identifier for the modeling protocol. | *blank* | <code>10</code> |
| `protocol_description` | Original description of the modeling protocol. | *blank* | 190 characters, see below |
| `representative_structure` | Representative structure filename listed by DBAASP. | *blank* | <code>representative_structure.png</code> |
| `secondary_structure` | Secondary structure filename from the source model. | *blank* | <code>secondary_structure.png</code> |
| `self_consistency` | Self-consistency filename listed by the source model. | *blank* | <code>self_consistency.png</code> |
| `trajectory_dcd` | Reported trajectory filename. | *blank* | <code>trajectory_dcd.dcd</code> |
| `trajectory_psf` | Reported companion structure filename. | *blank* | <code>trajectory_psf.psf</code> |
| `trajectory_with_water_dcd` | Reported trajectory filename for the model with water. | *blank* | <code>trajectory_with_water_dcd.dcd</code> |
| `trajectory_with_water_psf` | Reported companion structure filename for the model with water. | *blank* | <code>trajectory_with_water_psf.psf</code> |
| `metadata_json` | JSON preserving original types, nulls, empty strings and nested or unexposed fields. Some displayed values also occur here. | 2 characters, see below | 17 characters, see below |

<details>
<summary>Example B · protocol_description</summary>

```
 Peptide modeled in extended conformation and then minimized with chiral restraints in NAMD ahead of unrestrained minimization and dynamics in AceMD.  TIP3P water/250 mM NaCl/310K/CHARMM36m.
```

</details>

<details>
<summary>Example A · metadata_json</summary>

```
{}
```

</details>

<details>
<summary>Example B · metadata_json</summary>

```
{"protocolId":10}
```

</details>

## target_groups

[target_groups.csv](../dbaasp_data/extracted/target_groups.csv) · 68,765 rows · 5 columns

**One row** — One category attached to a peptide, such as Gram+ or Gram-.

**Why keep it?** Summarize broad target coverage. Use target_activities for the actual tested organism and endpoint.

One peptide can have several categories. These labels do not specify an individual strain or measurement.

| Column | Meaning | Example A · row 1 | Example B · row 2 |
|---|---|---|---|
| `dbaasp_id` | DBAASP identifier of the parent record. Use this to join the exported tables. | <code>DBAASPR_1</code> | <code>DBAASPR_1</code> |
| `group_index` | One-based position of this entry in the original list for its parent. | <code>1</code> | <code>2</code> |
| `name` | Broad category of target associated with the record. | <code>Gram+</code> | <code>Gram-</code> |
| `description` | Description supplied by DBAASP for this entry. | *blank* | *blank* |
| `metadata_json` | JSON preserving original types, nulls, empty strings and nested or unexposed fields. Some displayed values also occur here. | 2 characters, see below | 2 characters, see below |

<details>
<summary>Example A · metadata_json</summary>

```
{}
```

</details>

<details>
<summary>Example B · metadata_json</summary>

```
{}
```

</details>

## target_objects

[target_objects.csv](../dbaasp_data/extracted/target_objects.csv) · 25,192 rows · 5 columns

**One row** — One annotated structure, molecule or biological process associated with a peptide.

**Why keep it?** Explore molecular annotations separately from organism names. A label alone cannot establish a mechanism.

A lipid bilayer is a structure. Virus replication is a process. Both are recorded in the same source field.

| Column | Meaning | Example A · row 1 | Example B · row 13 |
|---|---|---|---|
| `dbaasp_id` | DBAASP identifier of the parent record. Use this to join the exported tables. | <code>DBAASPR_1</code> | <code>DBAASPR_14</code> |
| `object_index` | One-based position of this entry in the original list for its parent. | <code>1</code> | <code>2</code> |
| `name` | Molecule, structure or biological process annotated as a target. | <code>Lipid Bilayer</code> | <code>Virus replication</code> |
| `description` | Description supplied by DBAASP for this entry. | *blank* | *blank* |
| `metadata_json` | JSON preserving original types, nulls, empty strings and nested or unexposed fields. Some displayed values also occur here. | 2 characters, see below | 18 characters, see below |

<details>
<summary>Example A · metadata_json</summary>

```
{}
```

</details>

<details>
<summary>Example B · metadata_json</summary>

```
{"description":""}
```

</details>

## source_genes

[source_genes.csv](../dbaasp_data/extracted/source_genes.csv) · 5,175 rows · 12 columns

**One row** — One annotation about the origin of a peptide or its associated gene.

**Why keep it?** Separate where a peptide comes from from the organisms against which it was tested.

The source column identifies the origin. For an organism-conditioned evaluation, target_activities.target_original answers a different question.

| Column | Meaning | Example A · row 1 | Example B · row 4 |
|---|---|---|---|
| `dbaasp_id` | DBAASP identifier of the parent record. Use this to join the exported tables. | <code>DBAASPR_11</code> | <code>DBAASPR_15</code> |
| `gene_index` | One-based position of this entry in the original list for its parent. | <code>1</code> | <code>1</code> |
| `gene_id` | Identifier of the source-gene annotation. | <code>13</code> | <code>15</code> |
| `gene` | Reported gene symbol or label. | <code>CATHL1</code> | <code>HTN3</code> |
| `source` | Organism or biological source from which the peptide originates. | <code>Gallus gallus</code> | <code>Homo sapiens</code> |
| `kingdom` | Kingdom of the source organism. | <code>Animalia</code> | <code>Animalia</code> |
| `subkingdom` | Subkingdom label for the source organism. | <code>Eumetazoa</code> | <code>Eumetazoa</code> |
| `chromosome_location` | Chromosomal location when provided. | *blank* | *blank* |
| `locus` | Reported gene locus. | *blank* | *blank* |
| `plasmid` | Reported plasmid annotation. | *blank* | *blank* |
| `note` | Free-text note retained from this source entry. | *blank* | *blank* |
| `metadata_json` | JSON preserving original types, nulls, empty strings and nested or unexposed fields. Some displayed values also occur here. | 166 characters, see below | 166 characters, see below |

<details>
<summary>Example A · metadata_json</summary>

```
{"chromLoc":null,"dblink":{"name":"NCBI","url":"http://www.ncbi.nlm.nih.gov/gene/414337"},"id":13,"kingdom":{"name":"Animalia"},"locus":null,"note":"","plasmid":null}
```

</details>

<details>
<summary>Example B · metadata_json</summary>

```
{"chromLoc":null,"dblink":{"name":"NCBI","url":"http://www.ncbi.nlm.nih.gov/gene/3347"},"id":15,"kingdom":{"name":"Animalia"},"locus":null,"note":null,"plasmid":null}
```

</details>

## uniprots

[uniprots.csv](../dbaasp_data/extracted/uniprots.csv) · 17,117 rows · 8 columns

**One row** — One link between a DBAASP peptide record and a UniProt protein entry.

**Why keep it?** Trace precursor proteins, related entries or source annotations.

Both rows refer to one DBAASP record. The accession is uniprot_id. The separate id identifies the link itself.

| Column | Meaning | Example A · row 1 | Example B · row 2 |
|---|---|---|---|
| `dbaasp_id` | DBAASP identifier of the parent record. Use this to join the exported tables. | <code>DBAASPR_11</code> | <code>DBAASPR_11</code> |
| `uniprot_index` | One-based position of this entry in the original list for its parent. | <code>1</code> | <code>2</code> |
| `id` | Source ID for this link to a protein entry. | <code>94</code> | <code>95</code> |
| `uniprot_id` | Accession used to look up the linked UniProt protein. | <code>Q6QLQ5</code> | <code>C4PFJ7</code> |
| `url` | Source link to the UniProt entry. | <code>http://www.uniprot.org/uniprot/Q6QLQ5</code> | <code>http://www.uniprot.org/uniprot/C4PFJ7</code> |
| `description` | Description supplied by DBAASP for this entry. | *blank* | *blank* |
| `pro_peptide` | Reported precursor relationship, including any uncertainty in the label. | <code>Precursor</code> | <code>Probable Precursor</code> |
| `metadata_json` | JSON preserving original types, nulls, empty strings and nested or unexposed fields. Some displayed values also occur here. | 205 characters, see below | 217 characters, see below |

<details>
<summary>Example A · metadata_json</summary>

```
{"description":"","id":94,"proPeptide":{"description":"The amino acid sequence of the current peptide coincides with the part of the UniProt entry that represents a peptide precursor.","name":"Precursor"}}
```

</details>

<details>
<summary>Example B · metadata_json</summary>

```
{"description":"","id":95,"proPeptide":{"description":"The amino acid sequence of the current peptide coincides with the part of the UniProt entry that may represent a peptide precursor.","name":"Probable Precursor"}}
```

</details>

## articles

[articles.csv](../dbaasp_data/extracted/articles.csv) · 29,758 rows · 12 columns

**One row** — One publication associated with one DBAASP record. The authors are preserved in metadata_json.

**Why keep it?** Trace the evidence for a record and check whether the same studies recur across data partitions.

The same complex has two paper links. The local reference text on a measurement and an article’s PubMed ID are different identifiers.

| Column | Meaning | Example A · row 1 | Example B · row 2 |
|---|---|---|---|
| `dbaasp_id` | DBAASP identifier of the parent record. Use this to join the exported tables. | <code>DBAASPR_1</code> | <code>DBAASPR_1</code> |
| `article_index` | One-based position of this entry in the original list for its parent. | <code>1</code> | <code>2</code> |
| `article_id` | Source identifier for the publication annotation. | <code>2890</code> | <code>10826</code> |
| `title` | Article title as recorded. | <code>A novel heterodimeric antimicrobial peptide from the tree-frog Phyllomedusa distincta.</code> | <code>Structural features of distinctin affecting peptide biological and biochemical properties.</code> |
| `year` | Publication year. | <code>2001</code> | <code>2008</code> |
| `journal` | Journal name or abbreviation. | <code>FEBS Lett</code> | <code>Biochemistry</code> |
| `volume` | Journal volume. | <code>494</code> | <code>47</code> |
| `pages` | Reported article page range. | <code>85-89</code> | <code>7888-7899</code> |
| `pubmed_id` | PubMed identifier for the publication, if provided. | <code>11297740</code> | <code>18597491</code> |
| `pubmed_url` | PubMed link from the source. | <code>http://www.ncbi.nlm.nih.gov/pubmed/11297740</code> | <code>http://www.ncbi.nlm.nih.gov/pubmed/18597491</code> |
| `additional` | Additional publication details. | *blank* | *blank* |
| `metadata_json` | JSON preserving original types, nulls, empty strings and nested or unexposed fields. Some displayed values also occur here. | 547 characters, see below | 735 characters, see below |

<details>
<summary>Example A · metadata_json</summary>

```
{"additional":"","authors":[{"description":"","name":"Batista CV"},{"description":"","name":"Scaloni A"},{"description":"","name":"Rigden DJ"},{"description":"","name":"Silva LR"},{"description":"","name":"Rodrigues Romero A"},{"description":"","name":"Dukor R"},{"description":"","name":"Sebben A"},{"description":"","name":"Talamo F"},{"description":"","name":"Bloch C"}],"id":2890,"journal":{"description":"FEBS LETTERS","name":"FEBS Lett"},"pubmed":{"pubmedId":"11297740","pubmedUrl":"http://www.ncbi.nlm.nih.gov/pubmed/11297740"},"year":2001}
```

</details>

<details>
<summary>Example B · metadata_json</summary>

```
{"additional":"","authors":[{"description":"","name":"Dalla Serra M"},{"description":"","name":"Cirioni O"},{"description":"","name":"Vitale RM"},{"description":"","name":"Renzone G"},{"description":"","name":"Coraiola M"},{"description":"","name":"Giacometti A"},{"description":"","name":"Potrich C"},{"description":"","name":"Baroni E"},{"description":"","name":"Guella G"},{"description":"","name":"Sanseverino M"},{"description":"","name":"De Luca S"},{"description":"","name":"Scalise G"},{"description":"","name":"Amodeo P"},{"description":"","name":"Scaloni A"}],"id":10826,"journal":{"description":"","name":"Biochemistry"},"pubmed":{"pubmedId":"18597491","pubmedUrl":"http://www.ncbi.nlm.nih.gov/pubmed/18597491"},"year":2008}
```

</details>

## summary

[summary.csv](../dbaasp_data/reports/00_extraction/summary.csv) · 18 rows · 3 columns

**One row** — One exported table with its row count and number of distinct parent records.

**Why keep it?** Check whether a change affects the number of observations, the number of represented peptides or both.

A peptide can have several activity observations. This explains the difference between rows and distinct_parents.

| Column | Meaning | Example A · row 1 | Example B · row 2 |
|---|---|---|---|
| `table` | Name of the relevant extracted table. | <code>peptides</code> | <code>target_activities</code> |
| `rows` | Number of data rows in the corresponding CSV, excluding the header. | <code>25542</code> | <code>197338</code> |
| `distinct_parents` | Number of different dbaasp_id values represented in the table. | <code>25542</code> | <code>24919</code> |

## field_inventory

[field_inventory.csv](../dbaasp_data/reports/00_extraction/field_inventory.csv) · 34 rows · 8 columns

**One row** — One top-level JSON key, its destination table and counts across all source records.

**Why keep it?** Distinguish absent keys, explicit nulls, empty strings and empty lists before interpreting blank cells.

The sequence field contains 165 nulls and 506 empty strings. The targetActivities field is an array, so its item count and its empty-array count answer different questions.

| Column | Meaning | Example A · row 22 | Example B · row 29 |
|---|---|---|---|
| `source_key` | Top-level field in the original JSON. | <code>sequence</code> | <code>targetActivities</code> |
| `table` | Name of the relevant extracted table. | <code>peptides</code> | <code>target_activities</code> |
| `present` | Number of parent records containing the key, including null or empty values. | <code>25542</code> | <code>25542</code> |
| `absent` | Number of parent records without the key. | <code>0</code> | <code>0</code> |
| `null` | Number of explicit JSON null values. | <code>165</code> | <code>0</code> |
| `empty_string` | Number of empty strings stored under this key. | <code>506</code> | <code>0</code> |
| `empty_array` | Number of empty arrays stored under this key. | <code>0</code> | <code>623</code> |
| `array_items` | Total items across all arrays for this key. Scalar fields contribute zero. | <code>0</code> | <code>197338</code> |

## missing_values

[missing_values.csv](../dbaasp_data/reports/00_extraction/missing_values.csv) · 216 rows · 4 columns

**One row** — One column of an exported table and its blank-cell count.

**Why keep it?** Find unused or partially populated columns. Check the field inventory for the source of missing values.

The 671 blank sequence cells combine the 165 nulls and 506 empty strings. The hemolysis pH column is blank across this snapshot.

| Column | Meaning | Example A · row 5 | Example B · row 53 |
|---|---|---|---|
| `table` | Name of the relevant extracted table. | <code>peptides</code> | <code>hemolytic_cytotoxic_activities</code> |
| `column` | Exact CSV column name. | <code>sequence_original</code> | <code>pH</code> |
| `blank_cells` | Number of CSV cells with no text. Numeric zero is counted as a value. | <code>671</code> | <code>23692</code> |
| `rows` | Number of data rows in the corresponding CSV, excluding the header. | <code>25542</code> | <code>23692</code> |

## validation_issues

[validation_issues.csv](../dbaasp_data/reports/00_extraction/validation_issues.csv) · 443 rows · 5 columns

**One row** — One review flag, with the record ID, table and original field position.

**Why keep it?** Return to the exact source observation when a label or identifier is ambiguous. These flags did not remove any records.

One example concerns inconsistent MIC labels. The other has conflicting PDB identifiers. A single source row can have multiple flags.

| Column | Meaning | Example A · row 1 | Example B · row 206 |
|---|---|---|---|
| `dbaasp_id` | DBAASP identifier of the parent record. Use this to join the exported tables. | <code>DBAASPS_260</code> | <code>DBAASPR_12255</code> |
| `table` | Name of the relevant extracted table. | <code>target_activities</code> | <code>structures</code> |
| `source_field` | Name of the original source collection containing the flagged item. | <code>targetActivities</code> | <code>pdbs</code> |
| `source_index` | One-based position in the source collection. A single model object uses index 1. | <code>38</code> | <code>1</code> |
| `review_reason` | Reason for flagging the observation. The original row is retained. | <code>mic_label_disagreement</code> | <code>conflicting_pdb_ids</code> |
