const { syncDatabase } = require('../models');
const { testConnection } = require('./database');

const runMigration = async () => {
  console.log('🔄 Running database migration...\n');
  
  // Test connection first
  const connected = await testConnection();
  if (!connected) {
    console.error('❌ Migration failed: Database not reachable');
    process.exit(1);
  }
  
  // Sync database (create tables)
  const force = process.argv.includes('--force');
  if (force) {
    console.log('⚠️  Force flag detected - will drop and recreate tables');
  }
  
  const success = await syncDatabase(force);
  
  if (success) {
    console.log('\n✅ Migration completed successfully');
    process.exit(0);
  } else {
    console.error('\n❌ Migration failed');
    process.exit(1);
  }
};

runMigration();
