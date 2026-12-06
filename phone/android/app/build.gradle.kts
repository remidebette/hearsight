plugins {
    id("com.android.application")
    id("org.jetbrains.kotlin.android")
}

android {
    namespace = "org.hearsight.phone"
    compileSdk = 35
    defaultConfig {
        applicationId = "org.hearsight.phone"
        minSdk = 29  // AudioPlaybackCapture
        targetSdk = 35
        versionCode = 1
        versionName = "0.1"
        ndk { abiFilters += "arm64-v8a" }  // ONNX Runtime's library for phones only (it ships four)
    }
    buildTypes {
        // Timings are taken on the release build (a debuggable app runs slower); signed with the debug key
        release {
            isMinifyEnabled = false
            signingConfig = signingConfigs.getByName("debug")
        }
    }
    compileOptions {
        sourceCompatibility = JavaVersion.VERSION_17
        targetCompatibility = JavaVersion.VERSION_17
    }
    kotlinOptions { jvmTarget = "17" }
    // DisplayTest compares the Kotlin display with the PC's, from phone/display_ref.py's files
    testOptions { unitTests.all { it.systemProperty("displayRef", rootProject.file("../../out/phone/display").path); it.testLogging.showStandardStreams = true } }
}

dependencies {
    implementation("com.microsoft.onnxruntime:onnxruntime-android:1.22.0")
    testImplementation("junit:junit:4.13.2")
    testImplementation("org.json:json:20240303")  // android.jar's org.json is only stubs on the JVM
}
