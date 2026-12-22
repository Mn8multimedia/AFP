import React, {useEffect,useRef} from "react";
import * as T from "three";

// A curled lamina with a raised lip and a spiral leading edge.
function petal(k:number){
  const mesh=new T.PlaneGeometry(1,1,40,36), p=mesh.attributes.position;
  const colors=[];
  for(let n=0;n<p.count;n++){
    const u=p.getX(n)*2, v=p.getY(n)+.5;
    const breadth=.368*Math.pow(Math.sin(v*Math.PI),.53)*(.59+.64*v);
    const x=u*breadth+.14*v*v;
    const y=.032+v*(.95+.048*Math.sin(k*4))-.07*u*u*v*(1-v);
    const z=.24*Math.sin(v*Math.PI*.94)+.083*u*u*Math.sin(v*Math.PI)
      +.13*u*Math.sin(v*Math.PI)+.045*Math.sin(k+v*6)*v+.028*Math.pow(u,6)
      +.006*Math.sin(25*u+v)*Math.sin(v*Math.PI);
    p.setXYZ(n,x,y,z);
    const color=new T.Color("#ffad12").lerp(new T.Color("#fff9e8"),
      T.MathUtils.smoothstep(v+.18*Math.abs(u),.08,.51));
    color.multiplyScalar(.7+.3*T.MathUtils.smoothstep(v,0,.39));
    colors.push(color.r,color.g,color.b);
  }
  mesh.setAttribute("color",new T.Float32BufferAttribute(colors,3));
  mesh.computeVertexNormals();
  return mesh;
}
export function Flowers({running=true}:{running?:boolean}){
  const ref=useRef<HTMLCanvasElement>(null);
  useEffect(()=>{
    const canvas=ref.current!, motion=matchMedia("(prefers-reduced-motion: reduce)");
    if(!running||motion.matches||!canvas.getContext("webgl2",{alpha:true,antialias:true}))return;
    const renderer=new T.WebGLRenderer({canvas,alpha:true,antialias:true});
    renderer.setPixelRatio(Math.min(1.5,devicePixelRatio));
    const scene=new T.Scene(), camera=new T.PerspectiveCamera(38,1,.1,40);
    camera.position.z=10;
    const key=new T.DirectionalLight(0xffecd0,2.05);key.position.set(-3,5,4);
    const rim=new T.DirectionalLight(0xffdfad,2.35);rim.position.set(4,1,-2);
    scene.add(key,rim,new T.HemisphereLight(0xfffaff,0xffc99c,1.52));
    const ivory=new T.MeshStandardMaterial({vertexColors:true,side:T.DoubleSide,roughness:.52});
    const bloom=new T.Group(),geos:T.BufferGeometry[]=[];
    for(let k=0;k<5;k++){
      const g=petal(k);geos.push(g);
      const leaf=new T.Mesh(g,ivory);
      leaf.rotation.z=k*Math.PI*.4+.024*Math.sin(k);bloom.add(leaf);
    }
    const throat=new T.SphereGeometry(.075,18,12),gold=new T.MeshStandardMaterial({color:0xe69214});
    bloom.add(new T.Mesh(throat,gold));
    const cast=[[.10,.23,-1.4,.32,6.7],[.89,.76,1,.44,5.4],[.18,.87,2,.41,4.8],[.81,.06,-2,.31,7.3]];
    const blooms=cast.map(()=>bloom.clone());scene.add(...blooms);
    const size=()=>{const w=canvas.clientWidth,h=canvas.clientHeight;if(!w||!h)return;
      renderer.setSize(w,h,false);camera.aspect=w/h;camera.updateProjectionMatrix()};
    const observer=new ResizeObserver(size);observer.observe(canvas);size();
    let handle=0, time=0, last=performance.now();
    function frame(now:number){
      time+=Math.min(.06,(now-last)/1000);last=now;
      blooms.forEach((flower,j)=>{
        const [x,phase,z,r,period]=cast[j],f=(phase+time/period)%1;
        const depth=z+.4*Math.sin(time*1.4+j);
        const height=2*(10-depth)*Math.tan(19*Math.PI/180);
        const sway=.048*Math.sin(j*2+f*7)+.016*Math.sin(time*3+j);
        flower.position.set((x+sway-.5)*height*camera.aspect,
          (.63-1.26*f+.024*Math.sin(f*11+j))*height,depth);
        flower.rotation.set(.93*Math.sin(time*1.53+j*2),.45*Math.cos(time*1.14+j),j+time*(.37+.13*j));
        flower.scale.setScalar(r*Math.min(1,camera.aspect*1.34));
      });
      renderer.render(scene,camera);handle=requestAnimationFrame(frame);
    }
    const watch=new IntersectionObserver(([entry])=>{
      cancelAnimationFrame(handle);
      if(entry.isIntersecting&&!motion.matches)handle=requestAnimationFrame(frame);
    });watch.observe(canvas);
    return ()=>{cancelAnimationFrame(handle);watch.disconnect();observer.disconnect();
      geos.forEach(g=>g.dispose());throat.dispose();ivory.dispose();gold.dispose();renderer.dispose()};
  },[running]);
  return <canvas className="drift" aria-hidden="true" ref={ref}/>;
}

