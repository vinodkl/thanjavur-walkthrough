/** The app served for the real-model tests, with no reloading if source files change mid-run. */
import base from '../../../vite.config.ts';

export default { ...base, server: { ...base.server, hmr: false, watch: null } };
