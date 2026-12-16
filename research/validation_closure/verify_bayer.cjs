// Independent artifact contract verifier, not a reconstruction or detection-accuracy test.
function verify(result,commit){
  const assert=(ok,msg)=>{if(!ok)throw Error(msg)};
  const hash=s=>typeof s==="string"&&/^[a-f0-9]{64}$/.test(s);
  const finite=x=>typeof x==="number"&&Number.isFinite(x);
  const expectedCommit="e839cb8102b67026c649392af6f83f0f8966609f";
  const settings=["baseline_direct_640","bayer_direct_640","bayer_full_640","bayer_full_1024"];
  const cats=["no_mask","multiple_masks","single_ineligible","single_eligible"];
  assert(commit.trim()===expectedCommit,"unexpected source commit");
  assert(result.exploratory===true&&result.independent_fish_n===1&&result.physical_accuracy_verified===false&&result.whole_recording_verified===false&&result.original_pilot_frame_set_reused===false,"scientific scope mismatch");
  assert(result.weight_sha256==="7d1e41de1b55c0c3b7cccd4a17547fa547b34ad53a3a7a0132f58b2b008c55ad","checkpoint mismatch");
  assert(result.calibration_sha256?.left==="455cad0870f9f14250aff032bc3894899cee224c09700670206f38c247def138"&&result.calibration_sha256?.right==="d9cace325f54c078b6b88cc43afadf85a50661be3cd6b8e906d0d9c3eda79ae3","calibration mismatch");
  const p=result.source_prefix;
  assert(p.source_record===19408363&&p.prefix_sha256==="6f0d32608b5754389215934e09fcfb5fc0c43cedd932baed09f9a005351dd07e"&&p.prefix_bytes===33554432,"prefix identity mismatch");
  assert(p.whole_member_verified===false&&p.whole_archive_verified===false,"whole-member claim unsupported");
  assert(Number.isInteger(p.attempted_range_bytes)&&p.attempted_range_bytes<=64*1024*1024&&p.attempted_range_bytes>=p.range_transfer_bytes&&p.range_transfer_bytes>0&&Number.isInteger(p.retries)&&p.retries>=0,"network budget mismatch");
  assert(Number.isInteger(p.left_messages)&&p.left_messages>=7&&Number.isInteger(p.right_messages)&&p.right_messages>=7,"source messages missing");
  assert(Array.isArray(result.rows)&&result.rows.length===48,"incomplete inference grid");
  const map=new Map();
  for(const r of result.rows){
    assert(settings.includes(r.setting)&&Number.isInteger(r.left_ordinal)&&r.left_ordinal>=0&&r.left_ordinal<6&&["left","right"].includes(r.camera),"unexpected grid entry");
    const key=[r.setting,r.left_ordinal,r.camera].join(":");assert(!map.has(key),"duplicate grid entry");map.set(key,r);
    const pattern=r.camera==="left"?"gbrg":"rggb";
    assert(r.format===`bayer_${pattern}8; png compressed bayer_${pattern}8`,"encoding mismatch");
    assert(Number.isInteger(r.right_ordinal)&&r.right_ordinal>=0&&r.right_ordinal<p.right_messages&&finite(r.skew_ms)&&r.skew_ms>=0&&r.skew_ms<=20,"invalid pairing");
    assert(hash(r.payload_sha256)&&hash(r.input_sha256)&&finite(r.elapsed_s)&&r.elapsed_s>=0,"missing inference provenance");
    assert(Array.isArray(r.input_bgr_means)&&r.input_bgr_means.length===3&&r.input_bgr_means.every(x=>finite(x)&&x>=0&&x<=255),"invalid channel means");
    if(r.setting===settings[0])assert(Math.max(...r.input_bgr_means)-Math.min(...r.input_bgr_means)<1e-8,"baseline not replicated mosaic");
    assert(Number.isInteger(r.mask_count)&&r.mask_count>=0&&Number.isInteger(r.box_count)&&r.box_count>=0&&r.detections.length===r.box_count&&(!r.mask_count||r.mask_count===r.box_count),"invalid mask/box counts");
    for(const d of r.detections){
      assert(finite(d.confidence)&&d.confidence>=.5-1e-6&&d.confidence<=1&&Number.isInteger(d.class_id)&&d.class_id>=0,"invalid detection score");
      assert(Array.isArray(d.bbox_normalized)&&d.bbox_normalized.length===4&&d.bbox_normalized.every(finite),"invalid box");
      if(r.mask_count)assert(Number.isInteger(d.mask_pixels)&&d.mask_pixels>=0&&d.baseline_mask_eligible===(d.mask_pixels>=500&&Number.isInteger(d.border_distance_px)&&d.border_distance_px>=5),"mask eligibility mismatch");
      else assert(d.mask_pixels===null&&d.baseline_mask_eligible===false,"mask reported without mask");
    }
    const cat=r.mask_count===0?"no_mask":r.mask_count>1?"multiple_masks":r.detections[0].baseline_mask_eligible?"single_eligible":"single_ineligible";
    assert(r.category===cat,"category mismatch");
  }
  const rightOrdinals=new Set();
  for(let i=0;i<6;i++){
    const l=map.get([settings[0],i,"left"].join(":")),r=map.get([settings[0],i,"right"].join(":"));
    assert(l.right_ordinal===r.right_ordinal&&l.skew_ms===r.skew_ms&&!rightOrdinals.has(l.right_ordinal),"pair mismatch or reused right image");rightOrdinals.add(l.right_ordinal);
    for(const side of ["left","right"]){
      const base=map.get([settings[0],i,side].join(":"));
      for(const s of settings){
        const x=map.get([s,i,side].join(":"));
        assert(x.payload_sha256===base.payload_sha256&&x.right_ordinal===base.right_ordinal&&x.skew_ms===base.skew_ms,"unpaired diagnostic inputs");
      }
      assert(map.get([settings[2],i,side].join(":")).input_sha256===map.get([settings[3],i,side].join(":")).input_sha256,"resolution comparison changed input image");
    }
  }
  assert(Array.isArray(result.summary)&&result.summary.length===4,"missing summaries");
  const summary=settings.map(s=>{
    const rows=result.rows.filter(x=>x.setting===s);
    const v={setting:s,images:12};for(const c of cats)v[c]=rows.filter(x=>x.category===c).length;
    v.bilateral_eligible_pairs=Array.from({length:6},(_,i)=>i).filter(i=>rows.filter(x=>x.left_ordinal===i).every(x=>x.category==="single_eligible")).length;
    const published=result.summary.find(x=>x.setting===s);assert(published&&Object.keys(v).every(k=>v[k]===published[k]),"published summary inconsistent");
    return v;
  });
  return {outcome:summary.some(x=>x.bilateral_eligible_pairs>0)?"eligible_pairs_observed":"no_eligible_pairs",summary,primary_change_in_bilateral_pairs:summary[1].bilateral_eligible_pairs-summary[0].bilateral_eligible_pairs,independent_fish_n:1,physical_accuracy_verified:false};
}
function selftest(){
  const settings=["baseline_direct_640","bayer_direct_640","bayer_full_640","bayer_full_1024"],commit="e839cb8102b67026c649392af6f83f0f8966609f";
  const r={exploratory:true,independent_fish_n:1,physical_accuracy_verified:false,whole_recording_verified:false,original_pilot_frame_set_reused:false,weight_sha256:"7d1e41de1b55c0c3b7cccd4a17547fa547b34ad53a3a7a0132f58b2b008c55ad",calibration_sha256:{left:"455cad0870f9f14250aff032bc3894899cee224c09700670206f38c247def138",right:"d9cace325f54c078b6b88cc43afadf85a50661be3cd6b8e906d0d9c3eda79ae3"},source_prefix:{source_record:19408363,prefix_sha256:"6f0d32608b5754389215934e09fcfb5fc0c43cedd932baed09f9a005351dd07e",prefix_bytes:33554432,whole_member_verified:false,whole_archive_verified:false,attempted_range_bytes:35000000,range_transfer_bytes:35000000,retries:0,left_messages:7,right_messages:7},rows:[],summary:[]};
  for(const s of settings){
    const yes=s===settings[1];
    for(let i=0;i<6;i++)for(const camera of ["left","right"]){
      const p=camera==="left"?"gbrg":"rggb";r.rows.push({setting:s,left_ordinal:i,right_ordinal:i,camera,format:`bayer_${p}8; png compressed bayer_${p}8`,skew_ms:.5,payload_sha256:"a".repeat(64),input_sha256:"b".repeat(64),elapsed_s:.2,input_bgr_means:[100,100,100],mask_count:yes?1:0,box_count:yes?1:0,category:yes?"single_eligible":"no_mask",detections:yes?[{confidence:.9,class_id:0,bbox_normalized:[.1,.1,.8,.8],mask_pixels:1000,border_distance_px:5,baseline_mask_eligible:true}]:[]});
    }
    r.summary.push({setting:s,images:12,no_mask:yes?0:12,multiple_masks:0,single_ineligible:0,single_eligible:yes?12:0,bilateral_eligible_pairs:yes?6:0});
  }
  let n=0;if(verify(r,commit).primary_change_in_bilateral_pairs!==6)throw Error("positive fixture mismatch");n++;
  for(const mutate of [x=>x.rows.pop(),x=>x.rows[0].format="wrong",x=>x.rows[0].payload_sha256="c".repeat(64),x=>x.rows[0].input_bgr_means=[1,2,3],x=>x.rows[12].detections[0].mask_pixels=1,x=>x.summary[1].bilateral_eligible_pairs=5,x=>x.physical_accuracy_verified=true,x=>x.source_prefix.attempted_range_bytes=999999999,x=>x.rows[13].right_ordinal=6]){
    const x=JSON.parse(JSON.stringify(r));mutate(x);let fail=false;try{verify(x,commit)}catch{fail=true}if(!fail)throw Error("invalid fixture passed");n++;
  }
  return {synthetic_contract_tests_passed:n,empirical_result_tested:false};
}
if(require.main===module){const fs=require('node:fs'),path=require('node:path');const d=process.argv[2];if(d==='--self-test')console.log(JSON.stringify(selftest(),null,2));else{if(!d)throw Error('Provide extracted artifact directory');console.log(JSON.stringify(verify(JSON.parse(fs.readFileSync(path.join(d,'results.json'),'utf8')),fs.readFileSync(path.join(d,'source-commit.txt'),'utf8')),null,2));}}
module.exports={verify,selftest};
