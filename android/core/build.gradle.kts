// Shared by every feature module: the data layer (one repository per microservice, network, offline cache,
// device hardware, notifications), shared UI components, theme, navigation routes, resources and the
// AppContainer (manual dependency injection).
plugins {
    alias(libs.plugins.android.library)
    alias(libs.plugins.kotlin.compose)
    alias(libs.plugins.kotlin.serialization)
}

android {
    // Same package as the app's code, so the generated R and BuildConfig stay com.uplants.app.R / .BuildConfig.
    namespace = "com.uplants.app"
    compileSdk = 37

    defaultConfig {
        minSdk = 26

        // Set in gradle.properties (or override with -Puplants.apiHost=...).
        val apiHost = providers.gradleProperty("uplants.apiHost").getOrElse("http://10.0.2.2")
        val useFakeBackend = providers.gradleProperty("uplants.useFakeBackend").getOrElse("true")
        buildConfigField("String", "API_HOST", "\"${apiHost.trimEnd('/')}\"")
        buildConfigField("boolean", "USE_FAKE_BACKEND", useFakeBackend)
    }

    compileOptions {
        sourceCompatibility = JavaVersion.VERSION_17
        targetCompatibility = JavaVersion.VERSION_17
    }
    buildFeatures {
        compose = true
        buildConfig = true
    }
}

dependencies {
    // `api`: the feature modules use these too (Compose, ViewModel, navigation, images, media).
    api(libs.androidx.core.ktx)
    api(libs.androidx.activity.compose)
    api(libs.androidx.lifecycle.runtime.compose)
    api(libs.androidx.lifecycle.viewmodel.compose)
    api(libs.androidx.navigation.compose)
    api(libs.androidx.datastore.preferences)

    api(platform(libs.androidx.compose.bom))
    api(libs.androidx.compose.ui)
    api(libs.androidx.compose.ui.tooling.preview)
    api(libs.androidx.compose.material3)
    api(libs.androidx.compose.material.icons.extended)
    debugImplementation(libs.androidx.compose.ui.tooling)

    api(libs.kotlinx.serialization.json)
    api(libs.retrofit)
    implementation(libs.retrofit.kotlinx.serialization)
    implementation(libs.okhttp.logging)
    api(libs.coil.compose)
    implementation(libs.coil.network.okhttp)
    api(libs.androidx.media3.exoplayer)
    api(libs.androidx.media3.ui)
    api(libs.androidx.work.runtime)

    testImplementation(libs.junit)
}
