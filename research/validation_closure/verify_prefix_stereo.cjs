// Same-specimen exploratory stereo evidence contract; no physical accuracy inference.
function verify(result,native,skip,prior){
 const ok=(v,m)=>{if(!v)throw Error(m)};
 const f=x=>typeof x==="number"&&Number.isFinite(x);
 ok(result.exploratory===true&&result.independent_fish_n===1&&result.physical_id==="Fish 0"&&result.biological_context==="Dataset A post-mortem simulated swimming","scope");
 ok(result.physical_accuracy_verified===false&&result.clock_independently_verified===false&&result.biological_generalization===false,"unsupported claim");
 ok(result.manual_total_length_cm===31.5&&result.configuration==="bayer_full_1024"&&result.prior_artifact_id===17063261314,"reference or configuration");
 ok(result.endpoint==="1st-to-99th percentile span along leading 3D PCA axis; not reviewed anatomical total length","endpoint");
 ok(result.weight_sha256===prior.weight_sha256&&result.calibration_sha256.left===prior.calibration_sha256.left&&result.calibration_sha256.right===prior.calibration_sha256.right,"model or calibration mismatch");
 const p=result.source_prefix;ok(p.prefix_sha256===prior.source_prefix.prefix_sha256&&p.prefix_bytes===33554432&&p.attempted_range_bytes<=64*1024**2&&p.attempted_range_bytes>=p.range_transfer_bytes&&p.whole_member_verified===false&&p.whole_archive_verified===false,"prefix or budget");
 ok(result.planned_frames===6&&result.frame_results.length===6,"incomplete frames");
 let values=[],n=0,reproduced=0,bilateral=0;
 for(let i=0;i<6;i++){
  const r=result.frame_results[i];ok(r.planned_left_ordinal===i&&r.segmentation.length===2,"frame sequence");
  for(const [k,side] of ["left","right"].entries()){
   const q=prior.rows.find(x=>x.setting==="bayer_full_1024"&&x.left_ordinal===i&&x.camera===side),s=r.segmentation[k];ok(q&&s.camera===side&&r.right_ordinal===q.right_ordinal&&r.pair_skew_ms===q.skew_ms&&s.prior_category===q.category&&s.category_reproduced===(s.category===q.category),"paired provenance");
   if(s.category_reproduced)reproduced++;
   ok(Number.isInteger(s.mask_count)&&s.mask_count>=0&&s.detections.length===s.box_count&&(!s.mask_count||s.mask_count===s.box_count),"segmentation counts");
   const cat=s.mask_count===0?"no_mask":s.mask_count>1?"multiple_masks":s.detections[0].baseline_mask_eligible?"single_eligible":"single_ineligible";ok(s.category===cat,"category");
  }
  const both=r.segmentation.every(s=>s.category==="single_eligible");if(both)bilateral++;
  if(r.status==="rejected"){ok(typeof r.reason==="string"&&r.reason.length>0,"rejection reason");continue}
  ok(r.status==="accepted"&&both,"invalid acceptance");
  ok(Number.isInteger(r.stereo_supported_points)&&r.stereo_supported_points>=500&&f(r.left_mask_support_fraction)&&r.left_mask_support_fraction>=.3&&r.left_mask_support_fraction<=1&&r.points===Math.min(r.stereo_supported_points,4000),"stereo support");
  ok(f(r.extent_cm)&&r.extent_cm>0&&f(r.elevation_deg)&&r.elevation_deg>=0&&r.elevation_deg<=30&&f(r.longitudinal_variance_ratio)&&r.longitudinal_variance_ratio>=3,"extent");
  values.push(r.extent_cm);n+=r.points;
 }
 ok(result.accepted_frames===values.length,"acceptance count");
 let median=null;
 if(values.length){
  values.sort((a,b)=>a-b);median=(values[Math.floor((values.length-1)/2)]+values[Math.floor(values.length/2)])/2;
  ok(f(result.median_extent_cm)&&Math.abs(result.median_extent_cm-median)<1e-8&&f(result.median_extent_minus_manual_total_length_cm)&&Math.abs(result.median_extent_minus_manual_total_length_cm-(median-31.5))<1e-8,"summary");
  ok(native&&!skip&&native.matched_points===n&&native.coordinate_comparisons===3*n&&native.extent_comparisons===values.length&&f(native.max_absolute_difference_m)&&native.max_absolute_difference_m>=0&&native.max_absolute_difference_m<1e-8&&native.physical_validation===false,"native parity");
 } else ok(result.median_extent_cm===null&&result.median_extent_minus_manual_total_length_cm===null&&native===null&&skip,"missing no-estimate evidence");
 return {outcome:values.length?"exploratory_extent_observed":"completed_no_estimate",accepted_frames:values.length,segmentation_categories_reproduced:reproduced,bilateral_eligible_pairs:bilateral,median_extent_cm:median,coordinate_comparisons:values.length?3*n:0,physical_accuracy_verified:false};
}
function selftest(){
 const p={prefix_sha256:"a".repeat(64),prefix_bytes:33554432,attempted_range_bytes:35000000,range_transfer_bytes:35000000,whole_member_verified:false,whole_archive_verified:false},prior={source_prefix:p,weight_sha256:"b".repeat(64),calibration_sha256:{left:"c",right:"d"},rows:[]};
 const result={exploratory:true,independent_fish_n:1,physical_id:"Fish 0",biological_context:"Dataset A post-mortem simulated swimming",physical_accuracy_verified:false,clock_independently_verified:false,biological_generalization:false,manual_total_length_cm:31.5,configuration:"bayer_full_1024",prior_artifact_id:17063261314,endpoint:"1st-to-99th percentile span along leading 3D PCA axis; not reviewed anatomical total length",weight_sha256:prior.weight_sha256,calibration_sha256:prior.calibration_sha256,source_prefix:p,planned_frames:6,frame_results:[],accepted_frames:0,median_extent_cm:null,median_extent_minus_manual_total_length_cm:null};
 for(let i=0;i<6;i++){
  const r={planned_left_ordinal:i,right_ordinal:i,pair_skew_ms:.5,status:"rejected",reason:"synthetic rejection",segmentation:[]};
  for(const camera of ["left","right"]){prior.rows.push({setting:"bayer_full_1024",left_ordinal:i,right_ordinal:i,camera,skew_ms:.5,category:"single_eligible"});r.segmentation.push({camera,category:"single_eligible",prior_category:"single_eligible",category_reproduced:true,mask_count:1,box_count:1,detections:[{baseline_mask_eligible:true}]});}result.frame_results.push(r);
 }
 if(verify(result,null,true,prior).outcome!=="completed_no_estimate")throw Error("negative outcome");
 const q=JSON.parse(JSON.stringify(result));Object.assign(q.frame_results[0],{status:"accepted",stereo_supported_points:600,left_mask_support_fraction:.5,points:600,extent_cm:30,elevation_deg:5,longitudinal_variance_ratio:4});Object.assign(q,{accepted_frames:1,median_extent_cm:30,median_extent_minus_manual_total_length_cm:-1.5});
 const n={matched_points:600,coordinate_comparisons:1800,extent_comparisons:1,max_absolute_difference_m:1e-12,physical_validation:false};if(verify(q,n,false,prior).coordinate_comparisons!==1800)throw Error("positive outcome");
 let count=2;
 for(const mutate of [x=>x.physical_accuracy_verified=true,x=>x.frame_results[0].left_mask_support_fraction=.29,x=>x.frame_results.pop(),x=>x.frame_results[0].pair_skew_ms=21,x=>x.median_extent_cm=31.5,x=>x.frame_results[0].segmentation[0].category="no_mask"]){const x=JSON.parse(JSON.stringify(q));mutate(x);let fail=false;try{verify(x,n,false,prior)}catch{fail=true}if(!fail)throw Error("negative fixture");count++;}
 return {synthetic_contract_tests_passed:count,empirical_result_tested:false};
}
if(require.main===module){const fs=require('node:fs'),path=require('node:path');const d=process.argv[2];if(d==='--self-test')console.log(JSON.stringify(selftest(),null,2));else{if(!d||!process.argv[3])throw Error('Provide stereo artifact directory and prior results.json');const p=n=>path.join(d,n);const read=n=>JSON.parse(fs.readFileSync(p(n),'utf8'));const n=fs.existsSync(p('native-parity.json'))?read('native-parity.json'):null;console.log(JSON.stringify(verify(read('pilot.json'),n,fs.existsSync(p('native-parity-not-executed.txt')),JSON.parse(fs.readFileSync(process.argv[3],'utf8'))),null,2));}}
module.exports={verify,selftest};
