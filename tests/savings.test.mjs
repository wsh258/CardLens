import assert from "node:assert/strict";
import test from "node:test";
import { compareCost } from "../web/savings.js";

const rows = [{id:"A",net:"81.40"}, {id:"B",net:"80.95"}, {id:"C",net:null}];

test("a switch saves 45 cents", () => {
  assert.deepEqual(compareCost(rows,"A"), {bestId:"B",saving:"0.45"});
});
test("the cheapest card saves zero", () => {
  assert.deepEqual(compareCost(rows,"B"), {bestId:"B",saving:"0.00"});
});
test("unranked and missing cards cannot claim savings", () => {
  assert.equal(compareCost(rows,"C"), null);
  assert.equal(compareCost(rows,"other"), null);
});
test("the current card wins an exact tie across decimal scales", () => {
  assert.deepEqual(compareCost([{id:"A",net:"1.0"},{id:"B",net:"1.00"}],"B"), {bestId:"B",saving:"0.00"});
});
test("sub-cent prices stay exact", () => {
  assert.deepEqual(compareCost([{id:"A",net:"11.008"},{id:"B",net:"11"}],"A"), {bestId:"B",saving:"0.008"});
});
test("credits can bring a net cost below zero", () => {
  assert.deepEqual(compareCost([{id:"A",net:"0"},{id:"B",net:"-0.05"}],"A"), {bestId:"B",saving:"0.05"});
});
test("rank before rounding tiny differences", () => {
  const costs = [{id:"A",net:"1.00000000002"},{id:"B",net:"1.00000000001"}];
  assert.deepEqual(compareCost(costs,"A"), {bestId:"B",saving:"0.00000000001"});
});
