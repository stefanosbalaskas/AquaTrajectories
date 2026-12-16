// Independent compact-artifact contract verifier for FishSizing run 49893760570.
// This does not independently reconstruct images or validate biological accuracy.
function verify(p,i,n,commit,noParity){
  const assert=(ok,msg)=>{if(!ok)throw Error(msg)};
  const finite=(x)=>typeof x==="number"&&Number.isFinite(x);
  const close=(x,y)=>finite(x)&&finite(y)&&Math.abs(x-y)<1e-8;
  const sha="992a4a24fd207983f193829ae3823193f9ae6cff";
  const bag="5b4fcb3e099ebe7fa946f3a94bef87855b29aeef2d75626a62fcc30748c6b374";
  assert(commit.trim()===sha,"unexpected source commit");
  assert(p.physical_id==="Fish 0"&&p.independent_fish_n===1,"wrong specimen or biological n");
  assert(p.biological_context==="Dataset A post-mortem simulated swimming","wrong biological context");
  assert(p.manual_total_length_cm===31.5&&i.reference.manual_total_length_cm===31.5,"wrong manual reference");
  assert(i.member_integrity.sha256===bag&&p.source_member_sha256===bag&&i.member_integrity.uncompressed_bytes===2228761641,"wrong source member");
  assert(p.weight_git_blob==="12da7257c332c22b928a7af103d2d16ec3b17cf1"&&p.weight_sha256==="7d1e41de1b55c0c3b7cccd4a17547fa547b34ad53a3a7a0132f58b2b008c55ad","wrong checkpoint");
  assert(p.calibration_sha256.left==="455cad0870f9f14250aff032bc3894899cee224c09700670206f38c247def138"&&p.calibration_sha256.right==="d9cace325f54c078b6b88cc43afadf85a50661be3cd6b8e906d0d9c3eda79ae3","wrong calibration");
  assert(i.rosbag.image_topics.length===2&&i.rosbag.image_topics.every(t=>t.messages===485)&&i.rosbag.pairing_basis==="header_timestamp_ns"&&i.rosbag.one_to_one_pairs_within_limit===30&&i.rosbag.max_observed_pair_skew_ms<=20,"intake pairing contract failed");
  assert(p.physical_accuracy_verified===false&&p.clock_independently_verified===false&&p.biological_generalization===false&&i.whole_archive_checksum_verified===false&&i.outer_member_crc_verified===false,"unsupported scientific claim");
  assert(p.endpoint==="1st-to-99th percentile span along leading 3D PCA axis; not reviewed anatomical total length","endpoint changed");
  assert(p.planned_frames===6&&Array.isArray(p.frame_results)&&p.frame_results.length===6,"missing planned frames");
  let a=[], points=0;
  p.frame_results.forEach((r,j)=>{
    assert(r.planned_left_ordinal===5*j,"frame selection changed");
    if(r.status==="rejected"){assert(typeof r.reason==="string"&&r.reason.length>0,"missing rejection reason");return}
    assert(r.status==="accepted","unknown frame status");
    assert(finite(r.pair_skew_ms)&&r.pair_skew_ms>=0&&r.pair_skew_ms<=20,"skew threshold failed");
    assert(Number.isInteger(r.stereo_supported_points)&&r.stereo_supported_points>=500&&finite(r.left_mask_support_fraction)&&r.left_mask_support_fraction>=0.3&&r.left_mask_support_fraction<=1,"support threshold failed");
    assert(r.points===Math.min(4000,r.stereo_supported_points),"subsample count inconsistent");
    assert(finite(r.extent_cm)&&r.extent_cm>0&&finite(r.elevation_deg)&&r.elevation_deg>=0&&r.elevation_deg<=30&&finite(r.longitudinal_variance_ratio)&&r.longitudinal_variance_ratio>=3,"extent or orientation invalid");
    a.push(r.extent_cm);points+=r.points;
  });
  assert(p.accepted_frames===a.length,"accepted frame count inconsistent");
  if(!a.length){
    assert(p.median_extent_cm===null&&p.median_extent_minus_manual_total_length_cm===null,"estimate reported despite no accepted frames");
    assert(n===null&&noParity===true,"missing or contradictory native parity skip evidence");
    return {outcome:"completed_no_estimate",accepted_frames:0,planned_frames:6,independent_fish_n:1,physical_accuracy_verified:false};
  }
  a.sort((x,y)=>x-y);let m=(a[Math.floor((a.length-1)/2)]+a[Math.floor(a.length/2)])/2;
  assert(close(p.median_extent_cm,m)&&close(p.median_extent_minus_manual_total_length_cm,m-31.5),"median or discrepancy inconsistent");
  assert(n!==null&&!noParity&&n.matched_points===points&&n.coordinate_comparisons===3*points&&n.extent_comparisons===a.length&&finite(n.max_absolute_difference_m)&&n.max_absolute_difference_m>=0&&n.max_absolute_difference_m<1e-8&&n.physical_validation===false,"native R parity absent or inconsistent");
  return {outcome:"completed_descriptive_estimate",accepted_frames:a.length,planned_frames:6,independent_fish_n:1,median_extent_cm:m,discrepancy_cm:m-31.5,native_coordinate_comparisons:n.coordinate_comparisons,physical_accuracy_verified:false};
}
function selfTest(){
 const sha="992a4a24fd207983f193829ae3823193f9ae6cff", bag="5b4fcb3e099ebe7fa946f3a94bef87855b29aeef2d75626a62fcc30748c6b374";
 const i={reference:{manual_total_length_cm:31.5},member_integrity:{sha256:bag,uncompressed_bytes:2228761641},rosbag:{image_topics:[{messages:485},{messages:485}],pairing_basis:"header_timestamp_ns",one_to_one_pairs_within_limit:30,max_observed_pair_skew_ms:3.162953},whole_archive_checksum_verified:false,outer_member_crc_verified:false};
 const p={physical_id:"Fish 0",independent_fish_n:1,biological_context:"Dataset A post-mortem simulated swimming",manual_total_length_cm:31.5,source_member_sha256:bag,weight_git_blob:"12da7257c332c22b928a7af103d2d16ec3b17cf1",weight_sha256:"7d1e41de1b55c0c3b7cccd4a17547fa547b34ad53a3a7a0132f58b2b008c55ad",calibration_sha256:{left:"455cad0870f9f14250aff032bc3894899cee224c09700670206f38c247def138",right:"d9cace325f54c078b6b88cc43afadf85a50661be3cd6b8e906d0d9c3eda79ae3"},physical_accuracy_verified:false,clock_independently_verified:false,biological_generalization:false,endpoint:"1st-to-99th percentile span along leading 3D PCA axis; not reviewed anatomical total length",planned_frames:6,frame_results:Array.from({length:6},(_,j)=>({planned_left_ordinal:j*5,status:"rejected",reason:"synthetic test rejection"})),accepted_frames:0,median_extent_cm:null,median_extent_minus_manual_total_length_cm:null};
 const copy=x=>JSON.parse(JSON.stringify(x));let passes=0;
 if(verify(p,i,null,sha,true).outcome!=="completed_no_estimate")throw Error("zero case");passes++;
 const q=copy(p);q.frame_results[0]={planned_left_ordinal:0,status:"accepted",pair_skew_ms:1,stereo_supported_points:600,left_mask_support_fraction:.5,points:600,extent_cm:28,elevation_deg:5,longitudinal_variance_ratio:4};q.accepted_frames=1;q.median_extent_cm=28;q.median_extent_minus_manual_total_length_cm=-3.5;
 const n={matched_points:600,coordinate_comparisons:1800,extent_comparisons:1,max_absolute_difference_m:1e-12,physical_validation:false};
 if(verify(q,i,n,sha,false).outcome!=="completed_descriptive_estimate")throw Error("positive case");passes++;
 for(const mutate of [(a,b,c)=>{a.physical_accuracy_verified=true},(a,b,c)=>{a.frame_results.pop()},(a,b,c)=>{a.median_extent_cm=31.5},(a,b,c)=>{a.frame_results[0].left_mask_support_fraction=.29},(a,b,c)=>{c.coordinate_comparisons=1799},(a,b,c)=>{b.member_integrity.sha256="bad"},(a,b,c)=>{a.frame_results[0].planned_left_ordinal=1},(a,b,c)=>{a.frame_results[0].pair_skew_ms=21},(a,b,c)=>{a.independent_fish_n=6},(a,b,c)=>{c.max_absolute_difference_m=1e-7},(a,b,c)=>{a.frame_results[1].reason=""}]){
  const a=copy(q),b=copy(i),c=copy(n);mutate(a,b,c);let rejected=false;try{verify(a,b,c,sha,false)}catch{rejected=true}if(!rejected)throw Error("negative test accepted");passes++;
 }
 let rejected=false;try{verify(p,i,null,sha,false)}catch{rejected=true}if(!rejected)throw Error("skip without evidence accepted");passes++;
 return {synthetic_contract_tests_passed:passes,empirical_result_tested:false};
}
if (require.main === module) {
  const fs=require("node:fs"), path=require("node:path");
  if(process.argv[2]==="--self-test"){console.log(JSON.stringify(selfTest(),null,2));}
  else {
    const dir=process.argv[2];if(!dir)throw Error("Usage: node verify_fishsizing.cjs <extracted-artifact-directory> | --self-test");
    const f=name=>path.join(dir,name), read=name=>JSON.parse(fs.readFileSync(f(name),"utf8"));
    const n=fs.existsSync(f("native-parity.json"))?read("native-parity.json"):null;
    const skip=fs.existsSync(f("native-parity-not-executed.txt")) && fs.readFileSync(f("native-parity-not-executed.txt"),"utf8").includes("No accepted frames: native geometry comparison unavailable.");
    console.log(JSON.stringify(verify(read("pilot.json"),read("intake.json"),n,fs.readFileSync(f("source-commit.txt"),"utf8"),skip),null,2));
  }
}
module.exports={verify,selfTest};
