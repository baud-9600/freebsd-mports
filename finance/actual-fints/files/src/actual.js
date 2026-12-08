import api from '@actual-app/api';

// `downloadBudget` pulls the budget from the sync server into dataDir, so the
// budget must have been synced by a client at least once.
export async function withBudget(config, fn) {
  const init = {
    dataDir: config.dataDir,
    serverURL: config.serverUrl,
  };
  if (config.apiKey) {
    init.sessionToken = config.apiKey;
  } else {
    init.password = config.password;
  }

  await api.init(init);
  try {
    await api.downloadBudget(config.budgetSyncId);
    return await fn(api);
  } finally {
    await api.shutdown();
  }
}
