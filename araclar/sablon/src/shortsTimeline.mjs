// Kesit kaynağı değiştiğinde bir önceki görüntüyü yeni etiketin altında gösterme.
export const cutBetween = (a, b) => !a || !b || a.kind === 'video' || b.kind === 'video' || a.label !== b.label;

export const blockLabelAtFrame = (blocks, globalLabel, frame) => {
  const block = blocks.find(x => frame >= x.start && frame < x.end);
  return block && Object.prototype.hasOwnProperty.call(block, 'label') ? block.label : globalLabel;
};

export const blockDuration = (blocks, i, transition) => {
  const b = blocks[i];
  return Math.max(1, b.end - b.start) + (i < blocks.length - 1 && !cutBetween(b, blocks[i+1]) ? transition : 0);
};
