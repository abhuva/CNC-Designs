// Example prices for a design discussion, in euros. No billing or order endpoint.
const products={
  board:{name:"Juggleboard",price:219,desc:"Roll one ball away from you, then send another with your other hand. You can play on your own or sit opposite someone and roll the balls to each other."},
  track:{name:"Tracks",verb:"Roll",price:95,desc:"Roll a ball across the table. The pocket at the far end holds it until someone rolls it back.",tone:"#e5efea"},
  domino:{name:"Domino",verb:"Tip",price:165,desc:"Tip the first wooden card. When the last one falls, the other player can send the wave back.",tone:"#f7e7d6"},
  curve:{name:"Curves",verb:"Return",price:130,desc:"Lift the ball out of its seat and let it roll. Catch it on the far side or wait for it to come back.",tone:"#e8e8f5"},
  pendulum:{name:"Pendulum",verb:"Swing",price:145,desc:"Open your hand and let the ball swing through the frame. Catch it as it slows down.",tone:"#f6edce"}
};
const charges={support:{feet:0,plywood:105},magnet:30,smooth:15,coat:{spray:0,oil:0,clear:8,colour:18},mark:{none:0,paint:5,laser:8,engraved:14}};
const supports={feet:"Two layers + feet",plywood:"Three layers"};
const coats={oil:"Oil",clear:"Clear varnish",colour:"Coloured varnish"};
const boardCoats={spray:"Sage spray",...coats};
const marks={none:"None",paint:"Paint",laser:"Laser",engraved:"Engraved"};
const shades={Sage:"#9bcab0",Butter:"#ffda77",Sky:"#98bfed",Coral:"#f19179",Cream:"#fff0cd"};
const isBoard=o=>o.kind==="board";
const base=kind=>({kind,smooth:false,shade:"Sage",mark:"none",
  ...(kind==="board"?{support:"feet",coat:"spray"}:{magnet:false,coat:"oil"})});
const examples=[
  {...base("track"),coat:"colour",shade:"Sage",mark:"paint",smooth:true},
  {...base("curve"),coat:"clear",smooth:true,magnet:true,mark:"laser"},
  {...base("domino"),coat:"colour",shade:"Sky",magnet:true,mark:"engraved"},
  {...base("pendulum"),coat:"oil",smooth:true}
];
const price=p=>products[p.kind].price+charges.coat[p.coat]+charges.mark[p.mark]+(p.smooth?charges.smooth:0)
  +(isBoard(p)?charges.support[p.support]:p.magnet?charges.magnet:0);
