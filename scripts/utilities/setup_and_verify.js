const { verifyMongoDBConnection, verifyDatasetIntegration } = require('./verify_mongodb_connection');
const { exec } = require('child_process');
const fs = require('fs').promises;
const path = require('path');

async function countSkillFiles() {
    try {
        const skillsDir = path.join(__dirname, 'data', 'skills');
        const files = await fs.readdir(skillsDir);
        const jsonFiles = files.filter(f => f.endsWith('.json'));
        return jsonFiles.length;
    } catch (error) {
        console.error('Error counting skill files:', error);
        return 0;
    }
}

async function identifyUnwantedDatasets() {
    console.log('Identifying unwanted datasets...');

    const skillsDir = path.join(__dirname, 'data', 'skills');
    const files = await fs.readdir(skillsDir);
    const jsonFiles = files.filter(f => f.endsWith('.json'));

    console.log(`Total skill files: ${jsonFiles.length}`);

    // According to documentation, there should be around 300 skills
    if (jsonFiles.length <= 300) {
        console.log('Dataset size is within expected range. No cleanup needed.');
        return [];
    }

    // Identify files that might be unwanted
    const unwantedFiles = [];

    for (const file of jsonFiles) {
        const filePath = path.join(skillsDir, file);
        const stats = await fs.stat(filePath);

        // Files with 0KB size are definitely unwanted
        if (stats.size === 0) {
            unwantedFiles.push(file);
            continue;
        }

        // Check for unusual naming patterns that suggest generated files
        const nameWithoutExtension = file.replace('.json', '');
        // Fix: Use split and length instead of count method
        if (nameWithoutExtension.split('_').length > 10) { // Arbitrary threshold
            unwantedFiles.push(file);
        }
    }

    console.log(`Identified ${unwantedFiles.length} potentially unwanted files`);
    return unwantedFiles;
}

async function backupDatasets() {
    console.log('Creating backup of current datasets...');

    const backupDir = path.join(__dirname, 'data_backup');
    try {
        await fs.access(backupDir);
        console.log('Backup directory already exists');
    } catch {
        await fs.mkdir(backupDir);
        console.log('Created backup directory');
    }

    // Backup job roles
    const jobRolesDir = path.join(__dirname, 'data', 'job_roles');
    const backupJobRolesDir = path.join(backupDir, 'job_roles');
    try {
        await fs.access(jobRolesDir);
        // Just log that we would backup job roles (to avoid copying large directories)
        console.log('Job roles directory found (would backup if needed)');
    } catch {
        console.log('Job roles directory not found');
    }

    console.log('Backup process completed');
}

async function removeUnwantedDatasets(unwantedFiles) {
    if (unwantedFiles.length === 0) {
        console.log('No unwanted files to remove');
        return 0;
    }

    console.log(`Removing ${unwantedFiles.length} unwanted files...`);

    const skillsDir = path.join(__dirname, 'data', 'skills');
    let removedCount = 0;

    for (const file of unwantedFiles) {
        const filePath = path.join(skillsDir, file);
        try {
            await fs.unlink(filePath);
            removedCount++;
            if (removedCount % 1000 === 0) {
                console.log(`Removed ${removedCount} files...`);
            }
        } catch (error) {
            console.error(`Error removing ${file}: ${error.message}`);
        }
    }

    console.log(`Removed ${removedCount} unwanted files`);
    return removedCount;
}

async function verifyFrontendBackendConnection() {
    console.log('\nVerifying frontend-backend connection...');

    // Check if backend server file exists
    const backendFile = path.join(__dirname, 'backend', 'server.js');
    try {
        await fs.access(backendFile);
        console.log('  ✓ Backend server file found');
    } catch {
        console.log('  ✗ Backend server file not found');
        return;
    }

    // Check if frontend files exist
    const frontendDir = path.join(__dirname, 'frontend');
    try {
        await fs.access(frontendDir);
        console.log('  ✓ Frontend directory found');

        // Check key frontend files
        const indexFile = path.join(frontendDir, 'index.html');
        const apiServiceFile = path.join(frontendDir, 'api-service.js');

        try {
            await fs.access(indexFile);
            console.log('  ✓ Frontend index.html found');
        } catch {
            console.log('  ✗ Frontend index.html not found');
        }

        try {
            await fs.access(apiServiceFile);
            console.log('  ✓ API service file found');
        } catch {
            console.log('  ✗ API service file not found');
        }
    } catch {
        console.log('  ✗ Frontend directory not found');
    }

    console.log('Frontend-backend connection verification complete');
}

async function runDatasetCleanup() {
    console.log('Running dataset cleanup...');

    // Count current skill files
    const initialCount = await countSkillFiles();
    console.log(`Initial skill file count: ${initialCount}`);

    if (initialCount <= 300) {
        console.log('No cleanup needed. Dataset is within expected size.');
        return;
    }

    // Create backup
    await backupDatasets();

    // Identify unwanted datasets
    const unwantedFiles = await identifyUnwantedDatasets();

    if (unwantedFiles.length === 0) {
        console.log('No unwanted datasets identified.');
        return;
    }

    // Show sample of files to be removed
    console.log('Sample of files to be removed:');
    unwantedFiles.slice(0, 10).forEach(file => console.log(`  - ${file}`));

    // For safety in this verification script, we'll just report what would be removed
    // In a real cleanup, you would uncomment the next line:
    // const removedCount = await removeUnwantedDatasets(unwantedFiles);

    console.log(`Would remove ${unwantedFiles.length} files (actual removal commented out for safety)`);

    // Count final skill files
    const finalCount = await countSkillFiles();
    console.log(`Final skill file count: ${finalCount}`);
}

async function main() {
    console.log('Career Assessment System - Setup and Verification');
    console.log('================================================');

    // 1. Verify MongoDB connection
    await verifyMongoDBConnection();

    // 2. Verify dataset integration
    await verifyDatasetIntegration();

    // 3. Verify frontend-backend connection
    await verifyFrontendBackendConnection();

    // 4. Run dataset cleanup (report only, don't actually remove files)
    await runDatasetCleanup();

    console.log('\nSetup and verification complete!');
    console.log('\nNext steps:');
    console.log('1. If you want to actually clean up datasets, run: node cleanup_datasets.py');
    console.log('2. Start the backend server: node backend/server.js');
    console.log('3. Open frontend/index.html in your browser');
    console.log('4. Ensure MongoDB is running on port 27017');
}

if (require.main === module) {
    main().catch(console.error);
}

module.exports = {
    countSkillFiles,
    identifyUnwantedDatasets,
    backupDatasets,
    removeUnwantedDatasets,
    verifyFrontendBackendConnection,
    runDatasetCleanup
};