const { MongoClient } = require('mongodb');

// MongoDB connection - using local MongoDB instance
const MONGODB_URI = process.env.MONGODB_URI || 'mongodb://localhost:27017';
const DB_NAME = 'career_assessment_system';

async function verifyMongoDBConnection() {
    let client;

    try {
        console.log('Connecting to MongoDB...');
        client = new MongoClient(MONGODB_URI);
        await client.connect();
        console.log('✓ Connected to MongoDB successfully');

        const db = client.db(DB_NAME);

        // List all collections
        const collections = await db.listCollections().toArray();
        console.log(`\nDatabase collections:`);
        collections.forEach(collection => {
            console.log(`  - ${collection.name}`);
        });

        // Check if required collections exist
        const requiredCollections = [
            'users',
            'assessments',
            'profiles',
            'interviews',
            'interview_responses',
            'chatbot_interactions'
        ];

        console.log(`\nVerifying required collections:`);
        for (const collectionName of requiredCollections) {
            const collectionExists = collections.some(c => c.name === collectionName);
            if (collectionExists) {
                console.log(`  ✓ ${collectionName} collection exists`);

                // Count documents in collection
                const count = await db.collection(collectionName).countDocuments();
                console.log(`    Documents: ${count}`);
            } else {
                console.log(`  ✗ ${collectionName} collection missing`);
            }
        }

        // Test data insertion
        console.log(`\nTesting data insertion:`);
        const usersCollection = db.collection('users');

        // Insert a test user with a unique email
        const timestamp = Date.now();
        const testUser = {
            name: 'Test User',
            email: `test_${timestamp}@example.com`,
            phone: '1234567890',
            createdAt: new Date()
        };

        const result = await usersCollection.insertOne(testUser);
        console.log(`  ✓ Inserted test user with ID: ${result.insertedId}`);

        // Retrieve the test user
        const retrievedUser = await usersCollection.findOne({ email: `test_${timestamp}@example.com` });
        if (retrievedUser) {
            console.log(`  ✓ Retrieved test user: ${retrievedUser.name}`);
        } else {
            console.log(`  ✗ Failed to retrieve test user`);
        }

        // Delete the test user
        await usersCollection.deleteOne({ email: `test_${timestamp}@example.com` });
        console.log(`  ✓ Cleaned up test user`);

        console.log(`\nMongoDB connection verification complete!`);

    } catch (error) {
        console.error('✗ Failed to connect to MongoDB:', error.message);
        console.log('\nTroubleshooting tips:');
        console.log('1. Ensure MongoDB is running on your system');
        console.log('2. Check if MongoDB is listening on port 27017');
        console.log('3. Verify MongoDB URI in environment variables');
        console.log('4. Check firewall settings if MongoDB is on a remote server');
    } finally {
        if (client) {
            await client.close();
            console.log('\nClosed MongoDB connection');
        }
    }
}

// Function to verify dataset integration with MongoDB
async function verifyDatasetIntegration() {
    console.log('\nVerifying dataset integration with MongoDB...');

    try {
        // Read a sample skill file
        const fs = require('fs').promises;
        const path = require('path');

        const skillsDir = path.join(__dirname, 'data', 'skills');
        const skillFiles = await fs.readdir(skillsDir);
        const jsonFiles = skillFiles.filter(f => f.endsWith('.json'));

        if (jsonFiles.length > 0) {
            const sampleFile = jsonFiles[0];
            const sampleData = JSON.parse(await fs.readFile(path.join(skillsDir, sampleFile), 'utf8'));

            console.log(`  ✓ Successfully read sample skill file: ${sampleFile}`);
            console.log(`    Skill: ${sampleData.skill}`);
            console.log(`    Job Roles: ${sampleData.job_roles.length}`);

            // Check if questions exist
            if (sampleData.questions) {
                const totalQuestions = Object.values(sampleData.questions).reduce((sum, level) => sum + level.length, 0);
                console.log(`    Total Questions: ${totalQuestions}`);
            }
        } else {
            console.log('  ✗ No skill files found');
        }

        console.log('Dataset integration verification complete!');

    } catch (error) {
        console.error('✗ Failed to verify dataset integration:', error.message);
    }
}

async function main() {
    console.log('Career Assessment System - MongoDB Connection Verification');
    console.log('========================================================');

    await verifyMongoDBConnection();
    await verifyDatasetIntegration();
}

if (require.main === module) {
    main();
}

module.exports = { verifyMongoDBConnection, verifyDatasetIntegration };