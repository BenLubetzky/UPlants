// The app itself: MainActivity, the login / main-app switch and the navigation that ties the feature
// modules together. Each feature lives in feature/<name>; shared code in core/.
plugins {
    alias(libs.plugins.android.application)
    alias(libs.plugins.kotlin.compose)
    alias(libs.plugins.kotlin.serialization)
}

android {
    namespace = "com.uplants.app.main"
    compileSdk = 37

    defaultConfig {
        applicationId = "com.uplants.app"
        minSdk = 26
        // Not 37 yet: targeting Android 17 blocks local-network traffic (the emulator -> your PC's
        // backend at 10.0.2.2) unless the app requests ACCESS_LOCAL_NETWORK at runtime.
        targetSdk = 36
        versionCode = 1
        versionName = "0.1.0"
    }

    buildTypes {
        release {
            isMinifyEnabled = false
            proguardFiles(getDefaultProguardFile("proguard-android-optimize.txt"), "proguard-rules.pro")
        }
    }
    compileOptions {
        sourceCompatibility = JavaVersion.VERSION_17
        targetCompatibility = JavaVersion.VERSION_17
    }
    buildFeatures {
        compose = true
    }
}

dependencies {
    implementation(project(":core"))
    implementation(project(":feature:auth"))
    implementation(project(":feature:feed"))
    implementation(project(":feature:post"))
    implementation(project(":feature:publish"))
    implementation(project(":feature:profile"))
    implementation(project(":feature:search"))
    implementation(project(":feature:lists"))
    implementation(project(":feature:messages"))
    implementation(project(":feature:dashboard"))
    implementation(project(":feature:notifications"))

    debugImplementation(libs.androidx.compose.ui.tooling)
}
