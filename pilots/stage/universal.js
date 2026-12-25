// diogenes decode, universal looks: the same four scenes drawn in different styles.
import { W, H } from './lib.js';
export default async function (o) { return (await import(`./u_${o.v}.js`)).default(o); }
