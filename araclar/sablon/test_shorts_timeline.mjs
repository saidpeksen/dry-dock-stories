import assert from 'node:assert/strict';
import {test} from 'node:test';
import {cutBetween, blockLabelAtFrame, blockDuration} from './src/shortsTimeline.mjs';

const hybrid = [
  {kind:'image', start:0, end:18, label:'AI reconstruction'},
  {kind:'video', start:18, end:36, label:'Actual footage'},
  {kind:'image', start:36, end:54, label:'AI reconstruction'},
];

test('source boundary frame labels do not overlap', () => {
  const expected = ['AI reconstruction','AI reconstruction','Actual footage','Actual footage','AI reconstruction','AI reconstruction'];
  assert.deepEqual([0,17,18,35,36,53].map(f=>blockLabelAtFrame(hybrid,undefined,f)), expected);
  assert.deepEqual(hybrid.map((_,i)=>blockDuration(hybrid,i,8)), [18,18,18]);
  assert.equal(cutBetween(hybrid[0],hybrid[1]),true);
  assert.equal(cutBetween(hybrid[1],hybrid[2]),true);
});

test('legacy image/map keeps transition and global label', () => {
  const blocks = [{kind:'image',start:0,end:18},{kind:'map',start:18,end:36}];
  assert.equal(blockDuration(blocks,0,8),26);
  assert.equal(blockLabelAtFrame(blocks,'AI reconstruction',18),'AI reconstruction');
  assert.equal(cutBetween(blocks[0],blocks[1]),false);
});

test('explicit null overrides legacy label; equal labels preserve overlap between stills', () => {
  const blocks = [{kind:'image',start:0,end:18,label:null},{kind:'image',start:18,end:36,label:null}];
  assert.equal(blockLabelAtFrame(blocks,'AI reconstruction',0),null);
  assert.equal(blockDuration(blocks,0,8),26);
});
